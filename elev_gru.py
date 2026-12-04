"""Pre-registered pipeline (prereg_next_domain.md): imitation-trained GRU (+DAgger) -> Nexus progressive splitting -> P(K) on test instances.  usage: family gru_seed"""
import sys, json, random, collections, time
import numpy as np, jax, jax.numpy as jnp, optax
from elevator import *
fam, GS = sys.argv[1], int(sys.argv[2]); H = 16; G = 16; T = 60
TRAIN = [make_instance(s, fam) for s in range(101, 131)]; CRIT = [make_instance(s, fam) for s in range(131, 141)]; TEST = {s: make_instance(s, fam) for s in range(1, 13)}
cmi = {c: i for i, c in enumerate(CMDS)}; NIN = len(TEST[1].out(TEST[1].starts[0]))
teach = {id(m): teacher(m) for m in TRAIN}
def init(key):
    k = jax.random.split(key, 6); sc = 0.4
    return dict(Wz=jax.random.normal(k[0], (NIN, H)) * sc, Wr=jax.random.normal(k[1], (NIN, H)) * sc, Wn=jax.random.normal(k[2], (NIN, H)) * sc,
                Uz=jax.random.normal(k[3], (H, H)) * sc / 2, Ur=jax.random.normal(k[4], (H, H)) * sc / 2, Un=jax.random.normal(k[5], (H, H)) * sc / 2,
                bz=jnp.zeros(H), br=jnp.zeros(H), bn=jnp.zeros(H), Wo=jax.random.normal(jax.random.PRNGKey(7 + GS), (H, 4)) * 0.3, bo=jnp.zeros(4))
def cell(p, h, x):
    z = jax.nn.sigmoid(x @ p["Wz"] + h @ p["Uz"] + p["bz"]); r = jax.nn.sigmoid(x @ p["Wr"] + h @ p["Ur"] + p["br"])
    n = jnp.tanh(x @ p["Wn"] + r * (h @ p["Un"]) + p["bn"]); h2 = (1 - z) * n + z * h
    return h2 + jax.lax.stop_gradient(jnp.round(h2 * G) / G - h2)
def loss(p, X, Y, M):
    def step(h, x): h2 = cell(p, h, x); return h2, h2 @ p["Wo"] + p["bo"]
    _, logits = jax.lax.scan(step, jnp.zeros((X.shape[0], H)), jnp.swapaxes(X, 0, 1)); logits = jnp.swapaxes(logits, 0, 1)
    ce = optax.softmax_cross_entropy_with_integer_labels(logits, Y); return (ce * M).sum() / M.sum()
def fit(p, data, steps, lr=5e-3):
    X = np.zeros((len(data), T, NIN), np.float32); Y = np.zeros((len(data), T), np.int32); M = np.zeros((len(data), T), np.float32)
    for i, (os_, ys) in enumerate(data):
        L = min(T, len(os_)); X[i, :L] = np.array(os_[:L]); Y[i, :L] = ys[:L]; M[i, :L] = 1
    X, Y, M = map(jnp.array, (X, Y, M)); opt = optax.adam(lr); st = opt.init(p); gl = jax.jit(jax.value_and_grad(loss))
    for _ in range(steps):
        l, g = gl(p, X, Y, M); u, st = opt.update(g, st); p = optax.apply_updates(p, u)
    return p, float(l)
def teacher_data(ms):
    data = []
    for m in ms:
        dist, best = teach[id(m)]
        for s in m.starts:
            x = s; os_ = []; ys = []
            while len(os_) < T:
                o = m.out(x)
                if BAD(o) or GOAL(o): break
                os_.append(list(map(float, o))); ys.append(cmi[best[x]]); x = m.delta(x, best[x])
            if os_: data.append((os_, ys))
    return data
Pn = lambda p: {k: np.array(v, dtype=np.float64) for k, v in p.items()}
sg = lambda a: 1 / (1 + np.exp(-a))
def gstep(P, h, o):
    x = np.array(o, dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
    n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h
    return CMDS[int(np.argmax(h2 @ P["Wo"] + P["bo"]))], np.round(h2 * G) / G
def gru_run(P, m, Tm=200):
    ok = 0
    for s in m.starts:
        h = np.zeros(H); x = s
        for _ in range(Tm):
            o = m.out(x)
            if BAD(o): break
            if GOAL(o): ok += 1; break
            c, h = gstep(P, h, o); x = m.delta(x, c)
    return ok / len(m.starts)
def dagger(P, ms):
    data = []
    for m in ms:
        dist, best = teach[id(m)]
        for s in m.starts:
            h = np.zeros(H); x = s; os_ = []; ys = []
            for _ in range(T):
                o = m.out(x)
                if BAD(o) or GOAL(o) or x not in best: break
                os_.append(list(map(float, o))); ys.append(cmi[best[x]]); c, h = gstep(P, h, o); x = m.delta(x, c)
            if os_: data.append((os_, ys))
    return data
t0 = time.time(); p = init(jax.random.PRNGKey(GS)); data = teacher_data(TRAIN); p, l = fit(p, data, 500); print("teacher fit loss", round(l, 4), round(time.time() - t0), "s", flush=True)
for rnd in range(2):
    data += dagger(Pn(p), TRAIN); p, l = fit(p, data, 300); print("dagger", rnd, "loss", round(l, 4), len(data), round(time.time() - t0), "s", flush=True)
P = Pn(p)
# ---- extraction edges
hid = {tuple(np.zeros(H)): 0}; hv = [np.zeros(H)]; obs_id = {}; E = set()
def hidx(h):
    k = tuple(h)
    if k not in hid: hid[k] = len(hv); hv.append(h)
    return hid[k]
for m in TRAIN:
    for s in m.starts:
        h = np.zeros(H); x = s
        for _ in range(T):
            o = m.out(x)
            if BAD(o) or GOAL(o): break
            c, h2 = gstep(P, h, o); oi = obs_id.setdefault(o, len(obs_id)); E.add((hidx(h), oi, cmi[c], hidx(h2))); h = h2; x = m.delta(x, c)
for m in list(TEST.values()) + CRIT:
    for s in m.starts:
        for fam_o in [m.out(s)]: obs_id.setdefault(fam_o, len(obs_id))
E = sorted(E); eh, ei, ec, e2 = (np.array(v) for v in zip(*E)); NH = len(hv); NO = max(len(obs_id), int(ei.max()) + 1); HV = np.array(hv)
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
    return dict(K=K, out={(perm[k], i): int(out[k, i]) for k in range(K) for i in range(NO) if seen[k, i]}, nxt={(perm[k], i): perm[int(nx[k, i])] for k in range(K) for i in range(NO) if seen[k, i]})
def table_success(c, m, Tm=200):
    ok = 0
    for s in m.starts:
        k = 0; x = s
        for _ in range(Tm):
            o = m.out(x)
            if BAD(o): break
            if GOAL(o): ok += 1; break
            oi = obs_id.get(o)
            if oi is None or (k, oi) not in c["out"]: cmd = "FERMER"
            else: cmd = CMDS[c["out"][(k, oi)]]; k = c["nxt"][(k, oi)]
            x = m.delta(x, cmd)
    return ok / len(m.starts)
reach_extra = lambda c: float(np.mean([table_success(c, m) for m in CRIT]))
def progressive(Kmax, tries=10):
    cl = np.zeros(NH, int); res = {1: cl.copy()}; prev = None
    for K in range(2, Kmax + 1):
        bad = np.bincount(cl[eh], weights=mism(cl, K - 1).astype(float), minlength=K - 1); best = None
        for rs in range(tries):
            r = np.random.RandomState(rs); cand = cl.copy(); tgt = int(np.argsort(-bad)[rs % min(3, K - 1)]) if rs else int(bad.argmax()); idx = np.where(cl == tgt)[0]
            if len(idx) < 2: continue
            a, b = HV[r.choice(idx, 2, replace=False)]; side = ((HV[idx] - b) ** 2).sum(1) < ((HV[idx] - a) ** 2).sum(1); cand[idx[side]] = K - 1
            cand = lloyd(cand, K); sc = (reach_extra(to_cert(K, cand)), 1 - mism(cand, K).mean())
            if best is None or sc > best[0]: best = (sc, cand)
        if best is None: best = (prev or (0, 0), cl.copy())
        if prev is not None and best[0] < prev: best = (prev, cl.copy())
        prev = best[0]; cl = best[1]; res[K] = cl.copy()
    return res
parts = progressive(8); out = dict(family=fam, gru_seed=GS, gru={}, K={})
out["gru"] = {s: gru_run(P, m) for s, m in TEST.items()}
for K in (1, 2, 4, 8):
    c = to_cert(K, parts[K]); out["K"][K] = {s: table_success(c, m) for s, m in TEST.items()}
    print("K", K, "mean P", round(float(np.mean(list(out["K"][K].values()))), 3), "GRU", round(float(np.mean(list(out["gru"].values()))), 3), round(time.time() - t0), "s", flush=True)
json.dump(out, open(f"results_margin/elev/gru_{fam}_{GS}.json", "w"))
