"""Memory-requiring but generalisable task: goal bearing keeps only the sign along the heading. Fresh maps, progressive splitting (criterion: reach on extraction maps)."""
import sys, json, collections
import numpy as np
SEED = int(sys.argv[1]); KS = [int(k) for k in sys.argv[2].split(",")]; NA, NB = 20, 5; sys.argv = [sys.argv[0], str(SEED), str(NA), str(NB)]
exec(open("multimap_extend_cue.py").read().split("nn = len(")[0])
edges = {h: {i: (("GAUCHE" if not alpha2[i][1] else "DROITE") if (c == "AVANCER" and alpha2[i][0]) else c, h2) for i, (c, h2) in d.items()} for h, d in edges.items()}   # shield every edge
hs = sorted(set(edges) | {h for d in edges.values() for _, h in d.values()}, key=lambda h: (h != hk0, h)); hid = {h: n for n, h in enumerate(hs)}
cm = {c: n for n, c in enumerate(COMMANDS)}; NO = len(alpha2); NH = len(hs)
E = [(hid[h], i, cm[c], hid[h2]) for h, d in edges.items() for i, (c, h2) in d.items()]
eh, ei, ec, e2 = (np.array(v) for v in zip(*E)); HV = np.array(hs, dtype=np.float64) / 16.0
def tables(cl, K):
    cnt = np.zeros((K, NO, 4)); cnn = np.zeros((K, NO, K)); np.add.at(cnt, (cl[eh], ei, ec), 1); np.add.at(cnn, (cl[eh], ei, cl[e2]), 1)
    return cnt.argmax(2), cnn.argmax(2), cnt.sum(2) > 0
def mism(cl, K):
    out, nx, seen = tables(cl, K); return (out[cl[eh], ei] != ec) | (nx[cl[eh], ei] != cl[e2])
def lloyd(cl, K, iters=30):
    for _ in range(iters):
        out, nx, seen = tables(cl, K)
        mm = np.stack([np.bincount(eh, weights=((out[k][ei] != ec) | (nx[k][ei] != cl[e2])).astype(float) * seen[k][ei], minlength=NH) for k in range(K)], 1)
        new = mm.argmin(1)
        if (new == cl).all(): break
        cl = new
    return cl
def to_cert(K, cl):
    out, nx, seen = tables(cl, K); perm = {cl[0]: 0}; [perm.setdefault(k, len(perm)) for k in range(K)]
    return dict(K=K, out={(perm[k], alpha2[i]): COMMANDS[out[k, i]] for k in range(K) for i in range(NO) if seen[k, i]}, nxt={(perm[k], alpha2[i]): perm[nx[k, i]] for k in range(K) for i in range(NO) if seen[k, i]})
def reach_extra(c):
    t = collections.Counter()
    for m, S in extra: t.update({k: v for k, v in evaluate(c, m, S, "goal_reflex", 400).items() if k in ("reached", "starts")})
    return t["reached"] / t["starts"]
def progressive(Kmax, tries=6):
    cl = np.zeros(NH, int); res = {1: cl.copy()}; prev = None
    for K in range(2, Kmax + 1):
        bad = np.bincount(cl[eh], weights=mism(cl, K - 1).astype(float), minlength=K - 1); best = None
        for rs in range(tries):
            r = np.random.RandomState(rs); cand = cl.copy(); tgt = int(np.argsort(-bad)[rs % min(3, K - 1)]) if rs else int(bad.argmax()); idx = np.where(cl == tgt)[0]
            if len(idx) < 2: continue
            a, b = HV[r.choice(idx, 2, replace=False)]; side = ((HV[idx] - b) ** 2).sum(1) < ((HV[idx] - a) ** 2).sum(1); cand[idx[side]] = K - 1
            cand = lloyd(cand, K); sc = (reach_extra(to_cert(K, cand)), 1 - mism(cand, K).mean())
            if best is None or sc > best[0]: best = (sc, cand)
        if prev is not None and best[0] < prev: best = (prev, cl.copy())
        prev = best[0]; cl = best[1]; res[K] = cl.copy()
    return res
base = {n: [dict(r) for r in []] for n in SETS}
out = dict(seed=SEED, sets={}, K={})
parts = progressive(max(KS))
for name, maps in SETS.items():
    per = collections.defaultdict(list)
    for m, S in maps:
        per["reflex_only"].append({k: v for k, v in evaluate(dict(K=1, out={}, nxt={}), m, S, "reflex", 400).items() if k in ("reached", "crashed", "starts")}); per["baseline"].append({k: v for k, v in evaluate(dict(K=1, out={}, nxt={}), m, S, "goal_reflex", 400).items() if k in ("reached", "crashed", "starts")})
        per["gru"].append(run_gru(m, S, False)); per["gru_shield"].append(run_gru(m, S, True))
    out["sets"][name] = per
for K in KS:
    c = to_cert(K, parts[K]); r = dict(agree=float(1 - mism(parts[K], K).mean()), unsafe=len(unsafe_cells(c)), extra_reach=reach_extra(c))
    for name, maps in SETS.items():
        out["sets"][name][f"K{K}"] = [{k: v for k, v in evaluate(c, m, S, "goal_reflex", 400).items() if k in ("reached", "crashed", "starts")} for m, S in maps]
    out["K"][K] = r
    print("seed", SEED, "K", K, {k: round(v, 3) for k, v in r.items()}, {n: round(sum(x["reached"] for x in out["sets"][n][f"K{K}"]) / sum(x["starts"] for x in out["sets"][n][f"K{K}"]), 3) for n in SETS}, flush=True)
print("references", {n: {k: round(sum(x["reached"] for x in v) / sum(x["starts"] for x in v), 3) for k, v in per_.items() if not k.startswith("K")} for n, per_ in out["sets"].items()})
json.dump(out, open(f"results_margin/cue_run_seed{SEED}.json", "w"))
