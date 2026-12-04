"""Trust store (Addendum 34) : magasin de cles de confiance avec validite temporelle et revocation. Echec ferme."""
import json, os, re, base64, binascii, hashlib, datetime
MAX_BYTES = 1_000_000; MAX_KEYS = 256
class StoreInvalid(Exception): pass
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
def _date(x, what):
    if not isinstance(x, str) or not _DATE.match(x): raise StoreInvalid(f"{what}: date invalide")
    try: return datetime.date.fromisoformat(x)
    except ValueError: raise StoreInvalid(f"{what}: date invalide")
def parse_date(x): return _date(x, "--at")
def load(path):
    """-> {key_id: dict(raw, status, not_before, not_after, label)} ; leve StoreInvalid."""
    try:
        if not isinstance(path, str) or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES: raise StoreInvalid("fichier du magasin invalide ou trop gros")
        d = json.loads(open(path, "rb").read().decode("utf-8"))
    except (OSError, ValueError, UnicodeDecodeError, RecursionError): raise StoreInvalid("magasin illisible")
    if not isinstance(d, dict) or set(d) != {"version", "keys"} or d["version"] != 1 or isinstance(d["version"], bool) or not isinstance(d["keys"], list): raise StoreInvalid("structure du magasin invalide")
    if len(d["keys"]) > MAX_KEYS: raise StoreInvalid("trop de cles")
    out = {}
    for e in d["keys"]:
        if not isinstance(e, dict) or not {"key_id", "alg", "public_key_b64", "label", "status"} <= set(e) or not set(e) <= {"key_id", "alg", "public_key_b64", "label", "status", "not_before", "not_after"}: raise StoreInvalid("entree de cle mal formee")
        if e["alg"] != "ed25519" or e["status"] not in ("active", "revoked") or not isinstance(e["label"], str) or len(e["label"]) > 200 or not isinstance(e["key_id"], str) or not isinstance(e["public_key_b64"], str): raise StoreInvalid("champ de cle invalide")
        try: raw = base64.b64decode(e["public_key_b64"], validate=True)
        except (binascii.Error, ValueError): raise StoreInvalid("cle publique base64 invalide")
        if len(raw) != 32 or hashlib.sha256(raw).hexdigest() != e["key_id"]: raise StoreInvalid("key_id incoherent avec la cle")
        if e["key_id"] in out: raise StoreInvalid("key_id en double")
        nb = _date(e["not_before"], "not_before") if "not_before" in e else None; na = _date(e["not_after"], "not_after") if "not_after" in e else None
        if nb and na and nb > na: raise StoreInvalid("not_before posterieur a not_after")
        out[e["key_id"]] = dict(raw=raw, status=e["status"], nb=nb, na=na, label=e["label"])
    return out
def lookup(store, kid):
    """-> (message d'echec ou None, entree). Absent ou revoquee."""
    e = store.get(kid)
    if e is None: return "key_id de la signature absent du magasin de confiance", None
    if e["status"] == "revoked": return f"cle revoquee ({e['label'][:60]})", None
    return None, e
def window_msg(e, d, what="date de verification"):
    if e["nb"] and d < e["nb"]: return f"cle pas encore valide a la {what} {d}"
    if e["na"] and d > e["na"]: return f"cle expiree a la {what} {d}"
    return None
def resolve(store, kid, at):
    """-> (None, raw) si la cle est acceptable a la date `at`, sinon (message, None)."""
    e = store.get(kid)
    if e is None: return "key_id de la signature absent du magasin de confiance", None
    if e["status"] == "revoked": return f"cle revoquee ({e['label'][:60]})", None
    if e["nb"] and at < e["nb"]: return f"cle pas encore valide a la date {at}", None
    if e["na"] and at > e["na"]: return f"cle expiree a la date {at}", None
    return None, e["raw"]
