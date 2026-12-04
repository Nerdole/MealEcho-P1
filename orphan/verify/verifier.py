"""Verificateur independant et DURCI (Addendum 29). Contrat : verify_bundle ne leve jamais, ne compile jamais le C du paquet,
borne toutes les allocations, et renvoie toujours {verdict PASS|FAIL, claims, seconds}. Ne depend ni du GRU, ni de l'extraction, ni de l'extracteur K_fid."""
import json, os, re, tempfile, time, math, threading
from ..compilation.c import generate_c, has_forbidden
from ..compilation.verify_c import build as build_host, load as load_host, exhaustive_equiv
from ..analysis.function import evaluate_controller
from ..backends.registry import get_env
from ..target.cortexm import build as build_thumb, sizes, disasm_flags, Target
from ..core.controller import CompiledController
from .bundle import sha
import base64, binascii, hashlib
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.exceptions import InvalidSignature
SIGNED = ("controller.json", "edges.json", "controller.c", "certificate.json")
NOKEY = "NOT_CHECKED_NO_TRUSTED_KEY"
V, M, I, S, T = "VERIFIED", "MISMATCH", "INVALID", "SKIPPED_TOOL_MISSING", "NOT_RECHECKED_TIMEOUT"
MAX_FILE = 5_000_000; MAX_N = 256; MAX_O = 512; MAX_E = 100_000; MAX_NH = 100_000; MAX_NC = 16; BUILD_TIMEOUT = 60; SAT_BUDGET = 40_000_000
NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$"); BACKENDS = {"relay6": ("seed", 0, 10**6), "seqmem2": ("idx", 0, 11), "taxi": ("idx", 0, 3)}
class Invalid(Exception): pass
def _isint(x): return isinstance(x, int) and not isinstance(x, bool)
def _isnum(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
def _readjson(path):
    if not os.path.isfile(path): raise Invalid(f"fichier absent: {os.path.basename(path)}")
    if os.path.getsize(path) > MAX_FILE: raise Invalid(f"fichier trop gros: {os.path.basename(path)}")
    try: return json.loads(open(path, "rb").read().decode("utf-8"), parse_constant=lambda c: (_ for _ in ()).throw(Invalid("constante non finie")))
    except Invalid: raise
    except (UnicodeDecodeError, ValueError, RecursionError) as e: raise Invalid(f"JSON invalide dans {os.path.basename(path)}: {type(e).__name__}")
def _validate(cert, cd, ed):
    if not isinstance(cert, dict) or not isinstance(cd, dict) or not isinstance(ed, dict): raise Invalid("racine JSON de mauvais type")
    for k, t in (("name", str), ("env", dict), ("claims", dict), ("files", dict)):
        if not isinstance(cert.get(k), t): raise Invalid(f"certificat: champ {k} absent ou de mauvais type")
    if not NAME_RE.match(cert["name"]): raise Invalid("nom de controleur non valide (identifiant C attendu)")
    env = cert["env"]; b = env.get("backend")
    if not isinstance(b, str) or b not in BACKENDS: raise Invalid("backend d'environnement inconnu")
    key, lo, hi = BACKENDS[b]
    if not _isint(env.get(key)) or not lo <= env[key] <= hi: raise Invalid(f"specification d'environnement: {key} invalide")
    if "format_version" in cert and (not _isint(cert["format_version"]) or cert["format_version"] not in FORMATS_SUPPORTED): raise Invalid("format_version non supporte")
    cl = cert["claims"]
    for k in ("K", "n_commands", "thumb_text", "thumb_rodata", "ram_static", "thumb_max_instr"):
        if not _isint(cl.get(k)) or not 0 <= cl[k] <= 10**9: raise Invalid(f"revendication {k} invalide")
    for k in ("succ_model", "succ_cert", "touch"):
        if not _isnum(cl.get(k)) or not 0 <= cl[k] <= 1: raise Invalid(f"revendication {k} invalide")
    if not isinstance(cl.get("closure_status"), str): raise Invalid("revendication closure_status invalide")
    if not 2 <= cl["n_commands"] <= MAX_NC: raise Invalid("n_commands hors bornes")
    if not all(isinstance(v, str) for v in cert["files"].values()): raise Invalid("empreintes de mauvais type")
    NC = cl["n_commands"]; N = cd.get("n_states")
    if not _isint(N) or not 1 <= N <= MAX_N: raise Invalid("n_states hors bornes")
    obs = cd.get("obs")
    if not isinstance(obs, list) or not 1 <= len(obs) <= MAX_O: raise Invalid("obs invalide")
    for o in obs:
        if not isinstance(o, list) or len(o) > 32 or not all(_isint(x) and abs(x) < 10**9 for x in o): raise Invalid("observation invalide")
    if len({tuple(o) for o in obs}) != len(obs): raise Invalid("observations dupliquees")
    O = len(obs)
    for k, hi_ in (("cmd", NC), ("nxt", N)):
        t = cd.get(k)
        if not isinstance(t, list) or len(t) != N or any(not isinstance(r, list) or len(r) != O or any(not _isint(x) or not 0 <= x < hi_ for x in r) for r in t): raise Invalid(f"table {k} mal formee")
    if not _isint(cd.get("initial_state")) or not 0 <= cd["initial_state"] < N: raise Invalid("etat initial invalide")
    nh = ed.get("n_hidden")
    if not _isint(nh) or not 1 <= nh <= MAX_NH: raise Invalid("n_hidden hors bornes")
    a = cd.get("assign")
    if not isinstance(a, list) or len(a) != nh or any(not _isint(x) or not 0 <= x < N for x in a): raise Invalid("affectation mal formee")
    det = cd.get("determined")
    if not isinstance(det, list) or len(det) > N * O or any(not isinstance(p, list) or len(p) != 2 or not _isint(p[0]) or not _isint(p[1]) or not 0 <= p[0] < N or not 0 <= p[1] < O for p in det): raise Invalid("cases determinees invalides")
    E = ed.get("edges")
    if not isinstance(E, list) or len(E) > MAX_E: raise Invalid("aretes invalides ou trop nombreuses")
    for e in E:
        if not isinstance(e, list) or len(e) != 4 or not _isint(e[0]) or not _isint(e[3]) or not _isint(e[1]) or not isinstance(e[2], list) or not e[2] or len(e[2]) > NC: raise Invalid("arete mal formee")
        if not (0 <= e[0] < nh and 0 <= e[3] < nh and 0 <= e[1] < O and all(_isint(c) and 0 <= c < NC for c in e[2])): raise Invalid("arete hors plage")
def _peek(path):
    """Lecture indulgente (non fiable) : (key_id, version de la charge utile) ; sert seulement a choisir la cle et l'ordre des controles."""
    try:
        sg = json.loads(open(f"{path}/signature.json", "rb").read().decode("utf-8")); k = sg.get("key_id"); pj = json.loads(sg.get("payload")); v = pj.get("version") if isinstance(pj, dict) else None
        return (k if isinstance(k, str) else None), v
    except Exception: return None, None
def _authenticity(path, pubkey, store=None, at=None):
    """-> (status, detail). Avec `store` (chemin d'un trust store, Addendum 34) : politique de confiance multi-cles ; incompatible avec `pubkey`. Signature v2 (Addendum 35) : `signed_at` declaree par le signataire."""
    if store is not None:
        if pubkey is not None: return (I, "--pubkey et --trust-store sont incompatibles")
        from . import truststore as TS
        try: st = TS.load(store); when = TS.parse_date(at) if at is not None else __import__("datetime").datetime.now(__import__("datetime").timezone.utc).date()
        except TS.StoreInvalid as e: return (I, f"trust store invalide: {e}")
        kid0, ver0 = _peek(path)
        if kid0 is None: return _core(path, b"\0" * 32, "0" * 64, at)
        why, ent = TS.lookup(st, kid0)
        if why: return (M, why)
        if ver0 != 2:   # signature v1 : comportement A34 inchange (fenetre appliquee a la date de verification)
            w = TS.window_msg(ent, when)
            if w: return (M, w)
        return _core(path, ent["raw"], kid0, at, ent if ver0 == 2 else None)
    if pubkey is None: return (NOKEY, "aucune cle de confiance fournie")
    try:
        if not os.path.isfile(pubkey) or os.path.getsize(pubkey) > 10_000: return (I, "fichier de cle publique invalide")
        k = json.loads(open(pubkey, "rb").read().decode("utf-8"))
        if not isinstance(k, dict) or k.get("alg") != "ed25519" or not isinstance(k.get("public_key_b64"), str): return (I, "cle publique mal formee")
        raw = base64.b64decode(k["public_key_b64"], validate=True)
        if len(raw) != 32: return (I, "cle publique de longueur incorrecte")
        kid = hashlib.sha256(raw).hexdigest()
        if k.get("key_id") != kid: return (I, "key_id de la cle publique incoherent")
    except (OSError, ValueError, UnicodeDecodeError, binascii.Error, RecursionError): return (I, "fichier de cle publique illisible")
    return _core(path, raw, kid, at)
def _core(path, raw, kid, at=None, entry=None):
    sp = f"{path}/signature.json"
    if not os.path.isfile(sp): return (M, "signature absente")
    try:
        if os.path.getsize(sp) > 100_000: return (I, "signature.json trop gros")
        sg = json.loads(open(sp, "rb").read().decode("utf-8"))
        if not isinstance(sg, dict) or set(sg.keys()) != {"alg", "key_id", "payload", "signature"} or sg.get("alg") != "ed25519" or not all(isinstance(sg.get(x), str) for x in ("key_id", "payload", "signature")): return (I, "signature.json mal formee (schema strict)")
        sig = base64.b64decode(sg["signature"], validate=True)
        if len(sig) != 64: return (I, "signature de longueur incorrecte")
    except (OSError, ValueError, UnicodeDecodeError, binascii.Error, RecursionError): return (I, "signature.json illisible")
    if sg["key_id"] != kid: return (M, "key_id de la signature different de la cle de confiance")
    try: ed25519.Ed25519PublicKey.from_public_bytes(raw).verify(sig, sg["payload"].encode())
    except InvalidSignature: return (M, "signature invalide pour cette cle")
    signed_at = None; ver = 1
    try:
        pj = json.loads(sg["payload"])
        if isinstance(pj, dict) and pj.get("version") == 2 and not isinstance(pj.get("version"), bool):
            ver = 2; sa = pj.get("signed_at")
            if not isinstance(sa, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sa): return (I, "signed_at invalide")
            import datetime
            try: signed_at = datetime.date.fromisoformat(sa)
            except ValueError: return (I, "signed_at invalide")
    except (ValueError, RecursionError): pass
    try:
        d = dict(version=ver, name=json.loads(open(f"{path}/certificate.json", "rb").read())["name"], key_id=kid, files={f: sha(f"{path}/{f}") for f in SIGNED})
        if ver == 2: d["signed_at"] = sg_sa = json.loads(sg["payload"])["signed_at"]
        exp = json.dumps(d, sort_keys=True, separators=(",", ":"))
    except Exception: return (M, "charge utile non reconstructible depuis les fichiers")
    if exp != sg["payload"]: return (M, "charge utile signee differente des fichiers reels")
    if ver == 2:
        import datetime
        if at is None: vd = datetime.datetime.now(datetime.timezone.utc).date()
        else:
            from . import truststore as TS
            try: vd = TS.parse_date(at)
            except TS.StoreInvalid: return (I, "--at invalide")
        if signed_at > vd: return (M, f"signature datee dans le futur ({signed_at} > date de verification {vd})")
        if entry is not None:
            from . import truststore as TS
            w = TS.window_msg(entry, signed_at, "date de signature declaree")
            if w: return (M, w)
        return (V, f"signature valide (v2) ; signed_at={signed_at} declaree par le signataire (non prouvee) ; charge utile = fichiers reels")
    return (V, "signature valide et charge utile = fichiers reels")
def verify_bundle(path, min_timeout=120, pubkey=None, sandbox=True, trust_store=None, at=None):
    t0 = time.time()
    try: return _verify(path, min_timeout, t0, pubkey, sandbox, trust_store, at)
    except BaseException as e:   # contrat : aucune exception ne sort
        if isinstance(e, KeyboardInterrupt): raise
        return _final({"internal_error": (I, f"{type(e).__name__}: {str(e)[:150]}")}, t0)
def _verify(path, min_timeout, t0, pubkey=None, sandbox=True, trust_store=None, at=None):
    R = {}
    if isinstance(path, str) and os.path.isdir(path):
        try: R["authenticity"] = _authenticity(path, pubkey, trust_store, at)
        except Exception as e: R["authenticity"] = (I, f"{type(e).__name__}")
    if not isinstance(path, str) or not os.path.isdir(path): return _final({"schema": (I, "chemin de paquet invalide")}, t0)
    try:
        cert = _readjson(f"{path}/certificate.json"); cd = _readjson(f"{path}/controller.json"); ed = _readjson(f"{path}/edges.json"); _validate(cert, cd, ed)
        if not os.path.isfile(f"{path}/controller.c") or os.path.getsize(f"{path}/controller.c") > MAX_FILE: raise Invalid("controller.c absent ou trop gros")
        srcfile = open(f"{path}/controller.c", "rb").read().decode("utf-8")
    except Invalid as e: R["schema"] = (I, str(e)); return _final(R, t0)
    except (UnicodeDecodeError, OSError) as e: R["schema"] = (I, f"lecture impossible: {type(e).__name__}"); return _final(R, t0)
    cl = cert["claims"]; name = cert["name"]; R["schema"] = (V, "")
    bad = [f for f, h in cert["files"].items() if f in ("controller.json", "edges.json", "controller.c") and (not os.path.exists(f"{path}/{f}") or sha(f"{path}/{f}") != h)]
    missing = [f for f in ("controller.json", "edges.json", "controller.c") if f not in cert["files"]]
    R["integrity"] = (V, "") if not bad and not missing else (M, f"empreintes differentes ou absentes: {bad + missing}")
    obs_ids = {tuple(o): i for i, o in enumerate(cd["obs"])}; N = cd["n_states"]; O = len(cd["obs"])
    ctrl = CompiledController(assign=cd["assign"], cmd={(k, o): cd["cmd"][k][o] for k in range(N) for o in range(O)}, nxt={(k, o): cd["nxt"][k][o] for k in range(N) for o in range(O)}, determined=frozenset(tuple(x) for x in cd["determined"]), obs_ids=obs_ids, n_states=N)
    src = generate_c(ctrl, name)    # H3 : on ne compile JAMAIS le C du paquet, seulement le C regenere depuis controller.json valide
    R["c_regeneration"] = (V, "") if srcfile == src else (M, "controller.c != generation depuis controller.json (le fichier du paquet n'est jamais compile)")
    E = [(n, o, tuple(A), n2) for n, o, A, n2 in ed["edges"]]; a = ctrl.assign; bad = 0
    if a[0] != ctrl.initial_state: bad += 1
    for (n, o, A, n2) in E: bad += (ctrl.cmd[(a[n], o)] not in A or ctrl.nxt[(a[n], o)] != a[n2])
    R["fidelity_edges"] = (V, f"{len(E)} aretes") if bad == 0 else (M, f"{bad} aretes violees")
    R["no_forbidden_deps"] = (V, "") if not has_forbidden(src) else (M, "float/math/malloc dans le source")
    HEAVY = ("function", "closure", "compilation_host", "implementation_thumb", "minimality", "timing")
    if sandbox:
        from . import sandbox as sbx
        if not sbx.available(): R["sandbox"] = (I, "sandbox indisponible : etapes lourdes refusees (option explicite --no-sandbox pour passer outre, NON SURE)"); [R.__setitem__(k, (I, "non execute : sandbox requise")) for k in HEAVY]
        else:
            res, why = sbx.run_heavy(cert, cd, ed, min_timeout)
            if res is None: R["sandbox"] = (V, "travailleur confine (Landlock ABI %d)" % sbx.landlock_abi()); [R.__setitem__(k, (I, f"travailleur: {why}")) for k in HEAVY]
            else: R["sandbox"] = (V, "travailleur confine (Landlock ABI %d)" % sbx.landlock_abi()); R.update(res)
    else:
        from .heavy import heavy_claims
        R["sandbox"] = ("SKIPPED_NO_SANDBOX_REQUESTED", "etapes lourdes executees dans le processus du verificateur (non sur)"); R.update(heavy_claims(cert, cd, ed, min_timeout))
    R["fidelity_to_policy"] = ("NOT_VERIFIABLE_FROM_BUNDLE", "edges.json provient-il du GRU ? necessite le modele"); R["generalization"] = ("NOT_TESTED", "")
    return _final(R, t0, cert.get("format_version"))
VERIFIER_VERSION = "1.0"; FORMATS_SUPPORTED = (1,)
def _final(R, t0, fmt=None):
    verdict = "FAIL" if any(s in (M, I) for s, _ in R.values()) else "PASS"
    return dict(verdict=verdict, claims={k: dict(status=s, detail=d) for k, (s, d) in R.items()}, seconds=round(time.time() - t0, 2), verifier_version=VERIFIER_VERSION, formats_supported=list(FORMATS_SUPPORTED), format_version_seen=fmt)
