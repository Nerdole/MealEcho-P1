"""Domaine public Taxi-v4 (Gymnasium) pour l'Addendum 43. Deterministe, entierement defini par la table P de Gymnasium."""
import numpy as np
from taxi_table import INIT as _INIT, P as _P
NA = 6; CAP = 200
P = {s: [[(1.0, ns, rw, term)] for (a, ns, rw, term) in v] for s, v in _P.items()}
def decode(s):
    d = s % 4; s //= 4; p = s % 5; s //= 5; c = s % 5; r = s // 5; return r, c, p, d
INIT = list(_INIT)   # 300 departs legaux
def out(x):
    s, st = x
    if st == "goal": return (2,)
    if st == "bad": return (3,)
    return (1,) + decode(s)
def delta(x, a):
    s, st = x
    if st != "ok": return x
    pr, ns, rw, term = P[s][a][0]
    if term and rw == 20: return (ns, "goal")
    if rw == -10: return (ns, "bad")
    return (ns, "ok")
GOAL = lambda o: o == (2,); BAD = lambda o: o == (3,)
def featurize(o):
    v = np.zeros(19)
    if o[0] == 1: v[o[1]] = 1; v[5 + o[2]] = 1; v[10 + o[3]] = 1; v[15 + o[4]] = 1
    return v.tolist()
def starts_all(): return [(s, "ok") for s in INIT]
def split(seed=430000, held_per_pair=8):
    """Par couple (passager, destination) : 25 positions de taxi, 8 tenues a l'ecart (test), 17 en entrainement."""
    rng = np.random.default_rng(seed); tr, te = [], []
    pairs = {}
    for s in INIT:
        r, c, p, d = decode(s); pairs.setdefault((p, d), []).append(s)
    for k in sorted(pairs):
        L = sorted(pairs[k]); idx = rng.permutation(len(L)); te += [L[i] for i in idx[:held_per_pair]]; tr += [L[i] for i in idx[held_per_pair:]]
    return sorted(tr), sorted(te)
def ref_policy():
    """Plus court chemin vers la livraison (BFS arriere sur P, departage : plus petite action) -> dict etat->action."""
    from collections import deque
    dist = {}; nxt = {}; pred = {}
    for s in range(500):
        for a in range(NA):
            pr, ns, rw, term = P[s][a][0]
            if rw == -10: continue
            pred.setdefault(("goal" if (term and rw == 20) else ns), []).append((s, a))
    q = deque(); dist["goal"] = 0; q.append("goal")
    while q:
        u = q.popleft()
        for (s, a) in pred.get(u, []):
            if s not in dist: dist[s] = dist[u] + 1; q.append(s)
    pol = {}
    for s in range(500):
        if s not in dist: continue
        best = None
        for a in range(NA):
            pr, ns, rw, term = P[s][a][0]
            if rw == -10: continue
            t = "goal" if (term and rw == 20) else ns
            if t in dist and dist[t] == dist[s] - 1: best = a; break
        pol[s] = best
    return pol, dist
def split_pairs(seed=430001, n_held=3):
    """Partage principal (A43) : n_held couples (passager, destination) sur 12 tenus a l'ecart."""
    pairs = {}
    for s in INIT:
        r, c, p, d = decode(s); pairs.setdefault((p, d), []).append(s)
    keys = sorted(pairs); rng = np.random.default_rng(seed); held = [keys[i] for i in sorted(rng.permutation(12)[:n_held])]
    return sorted(s for k in keys if k not in held for s in pairs[k]), sorted(s for k in held for s in pairs[k]), held
