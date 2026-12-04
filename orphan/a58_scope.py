"""Addendum 58 : champ scope.disturbance (perturbations declarees). Module HORS du gel. Le verificateur recalcule avec le meme code que le producteur
(detecte falsification/derive, ne prouve pas l'independance du calcul). Entrees canoniques : N3 k=1,2 ; N1 eps=0.05,0.2."""
from .a58 import closure_k, reach_k, p80
from .scope import to_t
PROTO = "A58-1"; N3K = (1, 2); N1E = (0.05, 0.2); OKS = "VERIFIED"
def make_disturbance(cd, env, D):
    D = [to_t(x) for x in D]; det = {tuple(x) for x in cd["determined"]}; E = []
    for k in N3K:
        cells, unk = reach_k(cd, env, D, k); E.append(dict(kind="N3", k=k, closure_certified=bool(not (cells - det) and not unk), n_reachable_cells=len(cells), unknown_obs_reached=bool(unk)))
    for e in N1E:
        p = p80(cd, env, D, "N1", e); E.append(dict(kind="N1", eps=e, p_min="%.6f" % min(p), p_mean="%.6f" % (sum(p) / len(p))))
    return dict(protocol_id=PROTO, entries=E)
def _key(e): return ("N3", e.get("k")) if e.get("kind") == "N3" else (e.get("kind"), e.get("eps"))
def canon(dist): return sorted(([_key(e), sorted(e.items(), key=lambda kv: kv[0])] for e in dist["entries"]), key=lambda t: repr(t[0])) if isinstance(dist, dict) and isinstance(dist.get("entries"), list) and all(isinstance(e, dict) for e in dist["entries"]) else repr(dist)
def _ok_entry(e):
    if e.get("kind") == "N3": return set(e) == {"kind", "k", "closure_certified", "n_reachable_cells", "unknown_obs_reached"} and type(e["k"]) is int and type(e["closure_certified"]) is bool and type(e["n_reachable_cells"]) is int and type(e["unknown_obs_reached"]) is bool
    if e.get("kind") == "N1": return set(e) == {"kind", "eps", "p_min", "p_mean"} and isinstance(e["eps"], float) and isinstance(e["p_min"], str) and isinstance(e["p_mean"], str)
    return False
def verify_disturbance(bundle, cd, env, S, sc, require_dist):
    R = {}; dist = sc.get("disturbance")
    if dist is None: R["scope_dist_present"] = ("MISMATCH", "perturbations declarees absentes alors qu'elles sont exigees") if require_dist else ("NOT_DECLARED", "non declare"); return R
    R["scope_dist_present"] = (OKS, "")
    if not isinstance(dist, dict) or not isinstance(dist.get("entries"), list) or not isinstance(dist.get("protocol_id"), str) or not all(isinstance(e, dict) and _ok_entry(e) for e in dist["entries"]): R["scope_dist_schema"] = ("INVALID", "structure de disturbance invalide"); return R
    R["scope_dist_schema"] = (OKS, "")
    R["scope_dist_protocol"] = (OKS, PROTO) if dist["protocol_id"] == PROTO else ("MISMATCH", f"protocole {dist['protocol_id']!r} != {PROTO!r}")
    exp = make_disturbance(cd, env, S); ek = [_key(e) for e in exp["entries"]]; gk = [_key(e) for e in dist["entries"]]
    if sorted(map(repr, gk)) != sorted(map(repr, ek)): R["scope_dist_entries"] = ("MISMATCH", f"entrees declarees {gk} != entrees du protocole {ek}"); return R
    R["scope_dist_entries"] = (OKS, f"{len(ek)} entrees")
    ex = {repr(_key(e)): e for e in exp["entries"]}; wrong = [repr(_key(e)) for e in dist["entries"] if ex[repr(_key(e))] != e]
    R["scope_dist_values"] = (OKS, "recalcule == revendique") if not wrong else ("MISMATCH", "recalcule != revendique : " + ", ".join(wrong))
    return R
def summary(dist):
    out = []
    for e in dist["entries"]:
        if e["kind"] == "N3": out.append("N3 k=%d : fermeture %s (%d cellules atteintes)" % (e["k"], "conservee" if e["closure_certified"] else "perdue", e["n_reachable_cells"]))
        else: out.append("N1 eps=%s : succes min %s, moyen %s" % (e["eps"], e["p_min"], e["p_mean"]))
    return " ; ".join(out)
