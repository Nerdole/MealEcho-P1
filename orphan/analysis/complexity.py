import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from kfid_status import extract_kfid
from ..core.result import Result, EXACT, CENSORED
from ..core.controller import CompiledController
def relaxed_edges(model, theta):
    """theta = 0 : arete exacte. theta > 0 : commandes permises = celles dont le logit est a moins de theta de l'argmax."""
    out = []
    for (n, o, c, n2), lg in sorted(model.edges.items()):
        A = (c,) if theta <= 0 else tuple(a for a in range(model.n_commands) if lg[c] - lg[a] < theta or a == c)
        out.append((n, o, A, n2))
    return out
def theta_from_quantile(models, q):
    import numpy as np
    if q <= 0: return 0.0
    return float(np.quantile([m for mod in models for m in mod.margins().values()], q))
def relaxed_edges_random(model, n_relax, S, i):
    """Controle aleatoire : meme nombre d'aretes relachees tirees au hasard ; 2e commande aleatoire (graines fixees, comme A21)."""
    import random
    keys = sorted(model.edges); sel = set(random.Random(12345 + S * 1000 + i).sample(keys, n_relax)); out = []
    for k in keys:
        n, o, c, n2 = k
        A = (c,) if k not in sel else tuple(sorted({c, random.Random(hash((S, i, k)) % 10**9).choice([a for a in range(model.n_commands) if a != c])}))
        out.append((n, o, A, n2))
    return out
def minimal_controller(model, theta=0.0, kmax=20, timeout=300, Es=None):
    """-> (Result sur K, CompiledController ou None). Statut EXACT seulement si automate verifie sur les aretes."""
    Es = relaxed_edges(model, theta) if Es is None else Es; r = extract_kfid(Es, model.n_hidden, len(model.obs_ids), model.n_commands, kmax=kmax, timeout=timeout)
    scope = dict(model.scope, theta=theta, n_relaxed=sum(1 for e in Es if len(e[2]) > 1), search_limit=r["search_limit"], timeout_s=timeout)
    if r["status"] == "EXACT":
        a, cmd, nxt = r["machine"]; det = frozenset((a[n], o) for (n, o, A, n2) in Es)
        return Result(EXACT, value=r["value"], certificate="verified_on_observed_edges", scope=scope), CompiledController(a, cmd, nxt, det, model.obs_ids, r["value"])
    return Result(CENSORED, lower_bound=r["lower_bound"], reason=r["reason"], scope=scope), None
