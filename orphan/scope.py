"""Addendum 50 : domaine de verification D declare dans le certificat. Module HORS du gel (le verificateur gele n'est pas modifie) :
`verify_scoped` = verificateur gele (inchange) + controles de portee. usage:
  python -m orphan.scope verify BUNDLE --pubkey KEY [--no-sandbox] [--allow-no-scope]
  python -m orphan.scope check-start BUNDLE 'JSON_DU_DEPART'
La portee D est une liste explicite de departs ; le vérificateur recalcule par parcours exhaustif du graphe produit (etat env x etat controleur,
SANS horizon) l'ensemble des cellules atteintes depuis D. Hors perimetre : adequation de D aux departs reels (question 2)."""
import sys, json, os, hashlib
PROTOCOL = "A50-1"
ASSUMPTIONS = ["environnement fini et deterministe", "observation = env.out(etat)", "atteignabilite exhaustive du graphe produit, sans horizon",
               "observation inconnue du controleur : commande 0, etat inchange (cellule non declaree)", "portee limitee aux departs listes dans domain.starts"]
MAX_STARTS = 1_000_000; MAX_PRODUCT = 5_000_000
OKS, BAD = "VERIFIED", ("MISMATCH", "INVALID")
def to_t(x): return tuple(to_t(y) for y in x) if isinstance(x, (list, tuple)) else x
def to_l(x): return [to_l(y) for y in x] if isinstance(x, (list, tuple)) else x
def dkey(x): return json.dumps(to_l(x), separators=(",", ":"), sort_keys=True)
def dhash(starts): return hashlib.sha256("\n".join(sorted(dkey(s) for s in starts)).encode()).hexdigest()
def reach(cd, env, D):
    """Parcours exhaustif du graphe produit. -> (cellules atteintes {(etat, obs)}, obs_inconnue)."""
    oid = {tuple(o): i for i, o in enumerate(cd["obs"])}; cells = set(); unknown = False; seen = set(); stack = [(to_t(x), cd["initial_state"]) for x in D]
    while stack:
        x, st = stack.pop()
        if (x, st) in seen: continue
        seen.add((x, st))
        if len(seen) > MAX_PRODUCT: raise RuntimeError("graphe produit trop grand")
        o = env.out(x)
        if env.is_bad(o) or env.is_goal(o): continue
        if o not in oid: unknown = True; c = 0; ns = st
        else: oi = oid[o]; cells.add((st, oi)); c = cd["cmd"][st][oi]; ns = cd["nxt"][st][oi]
        stack.append((env.delta(x, c), ns))
    return cells, unknown
def status_of(cd, env, D):
    cells, unk = reach(cd, env, D); det = {tuple(x) for x in cd["determined"]}; und = cells - det
    return dict(closure_status_D="CERTIFIED_REACHABLE_COMPLETE" if not und and not unk else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN", n_reachable_cells=len(cells), n_undeclared_reached=len(und), unknown_obs_reached=unk), cells
def make_scope(cd, env, D):
    D = [to_t(x) for x in D]; st, _ = status_of(cd, env, D); Ds = sorted((to_l(x) for x in D), key=lambda s: json.dumps(s))
    return dict(protocol_id=PROTOCOL, assumptions=list(ASSUMPTIONS), domain=dict(kind="explicit", n_starts=len(D), hash=dhash(D), starts=Ds), **st)
def _isint(x): return isinstance(x, int) and not isinstance(x, bool)
def verify_scope(bundle, require=True, require_dist=False):
    """-> {claim: (statut, detail)}. Ne leve jamais."""
    R = {}
    try:
        from .backends.registry import get_env
        cert = json.load(open(f"{bundle}/certificate.json")); cd = json.load(open(f"{bundle}/controller.json"))
        sc = cert.get("scope")
        if sc is None:
            R["scope_present"] = ("MISMATCH", "portee absente alors qu'elle est exigee") if require else ("NOT_DECLARED", "portee non declaree : domaine implicite")
            return R
        R["scope_present"] = (OKS, "")
        d = sc.get("domain") if isinstance(sc, dict) else None
        if not isinstance(sc, dict) or not isinstance(d, dict) or not isinstance(d.get("starts"), list) or not _isint(d.get("n_starts")) or not isinstance(d.get("hash"), str) or d.get("kind") != "explicit" or len(d["starts"]) > MAX_STARTS \
           or not isinstance(sc.get("assumptions"), list) or not isinstance(sc.get("protocol_id"), str) or not isinstance(sc.get("closure_status_D"), str) or not _isint(sc.get("n_reachable_cells")) or not _isint(sc.get("n_undeclared_reached")) or not isinstance(sc.get("unknown_obs_reached"), bool):
            R["scope_schema"] = ("INVALID", "structure de scope invalide"); return R
        R["scope_schema"] = (OKS, "")
        R["scope_protocol"] = (OKS, PROTOCOL) if sc["protocol_id"] == PROTOCOL else ("MISMATCH", f"protocole {sc['protocol_id']!r} != {PROTOCOL!r}")
        R["scope_assumptions"] = (OKS, f"{len(ASSUMPTIONS)} hypotheses") if sc["assumptions"] == ASSUMPTIONS else ("MISMATCH", "hypotheses declarees != hypotheses du protocole")
        env = get_env(cert["env"]); S = [to_t(x) for x in d["starts"]]; keys = {dkey(x) for x in S}; probs = []
        if len(keys) != len(S): probs.append("departs dupliques")
        if d["n_starts"] != len(S): probs.append(f"n_starts {d['n_starts']} != {len(S)}")
        if d["hash"] != dhash(S): probs.append("empreinte du domaine != departs listes")
        bad = 0
        for x in S:
            try: env.out(x)
            except Exception: bad += 1
        if bad: probs.append(f"{bad} departs invalides pour l'environnement")
        R["scope_domain"] = (OKS, f"{len(S)} departs, empreinte {d['hash'][:12]}") if not probs else ("MISMATCH", "; ".join(probs))
        if bad or not S: R["scope_closure"] = ("INVALID", "domaine vide ou invalide : fermeture non recalculable"); return R
        st, _ = status_of(cd, env, S); wrong = [k for k in ("closure_status_D", "n_reachable_cells", "n_undeclared_reached") if st[k] != sc[k]] + (["unknown_obs_reached"] if st["unknown_obs_reached"] != sc["unknown_obs_reached"] else [])
        R["scope_closure"] = (OKS, f"{st['closure_status_D']} ; {st['n_reachable_cells']} cellules atteintes, {st['n_undeclared_reached']} non declarees") if not wrong else ("MISMATCH", "recalcule != revendique : " + ", ".join(f"{k} {sc[k]} != {st[k]}" for k in wrong))
        if sc.get("disturbance") is not None or require_dist:
            from .a58_scope import verify_disturbance
            R.update(verify_disturbance(bundle, cd, env, S, sc, require_dist))
    except Exception as e: R["scope_internal_error"] = ("INVALID", f"{type(e).__name__} {str(e)[:100]}")
    return R
def verify_scoped(bundle, pubkey, sandbox=True, require=True, require_dist=False):
    from .verify.verifier import verify_bundle, _final
    import time; t0 = time.time(); r = verify_bundle(bundle, pubkey=pubkey, sandbox=sandbox); S = verify_scope(bundle, require, require_dist)
    cl = dict(r.get("claims", {})); cl.update({k: dict(status=s, detail=dd) for k, (s, dd) in S.items()})
    verdict = "FAIL" if any(v["status"] in BAD for v in cl.values()) else "PASS"
    return dict(r, verdict=verdict, claims=cl, scope_checked=True)
def check_start(bundle, x):
    """IN_SCOPE / OUT_OF_SCOPE / SCOPE_INVALID pour un depart x. Verifie d'abord l'integrite interne de la portee (n_starts, empreinte)."""
    try:
        sc = json.load(open(f"{bundle}/certificate.json")).get("scope")
        if not isinstance(sc, dict): return "SCOPE_ABSENT"
        d = sc["domain"]; S = [to_t(s) for s in d["starts"]]
        if d["n_starts"] != len(S) or d["hash"] != dhash(S): return "SCOPE_INVALID"
        return "IN_SCOPE" if dkey(x) in {dkey(s) for s in S} else "OUT_OF_SCOPE"
    except Exception: return "SCOPE_INVALID"
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("verify", "check-start"): print(__doc__); sys.exit(2)
    if a[0] == "check-start": v = check_start(a[1], json.loads(a[2])); print(v); sys.exit(0 if v == "IN_SCOPE" else 3)
    pk = a[a.index("--pubkey") + 1] if "--pubkey" in a else None; r = verify_scoped(a[1], pk, sandbox="--no-sandbox" not in a, require="--allow-no-scope" not in a, require_dist="--require-disturbance" in a)
    print(json.dumps(r, indent=1)); sys.exit(0 if r["verdict"] == "PASS" else 1)
