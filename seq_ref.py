"""Addendum 5: reference-policy manipulation.  usage: python relay_ref.py COND SEED   (COND in full|mid|min)"""
import sys, os, json, time, collections
import numpy as np, jax, jax.numpy as jnp, optax
import sys, os, json, time, collections
import numpy as np, jax, jax.numpy as jnp, optax
from seqmem import make, instances, CMDS, GOAL, BAD, featurize, MIN_STATES
GS = int(sys.argv[1]); H = 16; G = 16; T = 14; NI_ = len(instances())
TRAIN = [make(i, "train") for i in range(NI_)]; CRIT = [make(i, "crit") for i in range(NI_)]; TEST = {i: make(i, "test") for i in range(NI_)}
cmi = {c: i for i, c in enumerate(CMDS)}; FZ = featurize; NIN = len(FZ(TRAIN[0].out(TRAIN[0].starts[0])))
def ref_best(m):
    return {st: (0 if m.req(st) is None else m.req(st)) for st in m.states if st[2] == 0}
best_of = {id(m): ref_best(m) for m in TRAIN}
def init(key):
    k = jax.random.split(key, 6); sc = 0.4
    return dict(Wz=jax.random.normal(k[0], (NIN, H)) * sc, Wr=jax.random.normal(k[1], (NIN, H)) * sc, Wn=jax.random.normal(k[2], (NIN, H)) * sc,
                Uz=jax.random.normal(k[3], (H, H)) * sc / 2, Ur=jax.random.normal(k[4], (H, H)) * sc / 2, Un=jax.random.normal(k[5], (H, H)) * sc / 2,
                bz=jnp.zeros(H), br=jnp.zeros(H), bn=jnp.zeros(H), Wo=jax.random.normal(jax.random.PRNGKey(7 + GS), (H, 2)) * 0.3, bo=jnp.zeros(2))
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
Pn = lambda p: {k: np.array(v, dtype=np.float64) for k, v in p.items()}
sg = lambda a: 1 / (1 + np.exp(-a))
def gstep(P, h, o):
    x = np.array(FZ(o), dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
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
def data_from(ms, P=None):
    data = []
    for m in ms:
        b = best_of[id(m)]
        for s0 in m.starts:
            h = np.zeros(H); x = s0; os_ = []; ys = []
            for _ in range(T):
                o = m.out(x)
                if BAD(o) or GOAL(o): break
                os_.append(FZ(o)); ys.append(cmi[b[x]])
                if P is None: x = m.delta(x, b[x])
                else: c, h = gstep(P, h, o); x = m.delta(x, c)
            if os_: data.append((os_, ys))
    return data
t0 = time.time(); p = init(jax.random.PRNGKey(GS)); data = data_from(TRAIN); p, l = fit(p, data, 1000)
for rnd in range(3): data += data_from(TRAIN, Pn(p)); p, l = fit(p, data, 500)
P = Pn(p); out = dict(seed=GS, loss=l, crit=float(np.mean([gru_run(P, m) for m in CRIT])))
print(GS, "loss", round(l, 3), "CRIT", round(out["crit"], 3), round(time.time() - t0), "s", flush=True)
# ---- per-instance extraction (Addendum 5)
def extract(m, Kmax=10, tries=10):
    hid = {tuple(np.zeros(H)): 0}; hv = [np.zeros(H)]; oid = {}; E = set()
    def hidx(h):
        k = tuple(h)
        if k not in hid: hid[k] = len(hv); hv.append(h)
        return hid[k]
    for s in m.starts:
        h = np.zeros(H); x = s
        for _ in range(200):
            o = m.out(x)
            if BAD(o) or GOAL(o): break
            c, h2 = gstep(P, h, o); oi = oid.setdefault(o, len(oid)); E.add((hidx(h), oi, cmi[c], hidx(h2))); h = h2; x = m.delta(x, c)
    E = sorted(E); eh, ei, ec, e2 = (np.array(v) for v in zip(*E)); NH = len(hv); NO = len(oid); HV = np.array(hv)
    def tables(cl, K):
        cnt = np.zeros((K, NO, 5)); cnn = np.zeros((K, NO, K)); np.add.at(cnt, (cl[eh], ei, ec), 1); np.add.at(cnn, (cl[eh], ei, cl[e2]), 1)
        return cnt.argmax(2), cnn.argmax(2), cnt.sum(2) > 0
    def mism(cl, K):
        o_, nx, seen = tables(cl, K); return (o_[cl[eh], ei] != ec) | (nx[cl[eh], ei] != cl[e2])
    def lloyd(cl, K, iters=30):
        for _ in range(iters):
            o_, nx, seen = tables(cl, K)
            mm = np.stack([np.bincount(eh, weights=((o_[k][ei] != ec) | (nx[k][ei] != cl[e2])).astype(float) * seen[k][ei], minlength=NH) for k in range(K)], 1); new = mm.argmin(1)
            if (new == cl).all(): break
            cl = new
        return cl
    def succ(cl, K):
        o_, nx, seen = tables(cl, K); perm = {cl[0]: 0}; [perm.setdefault(k, len(perm)) for k in range(K)]; inv_o = {v: k for k, v in oid.items()}; ok = 0
        for s in m.starts:
            k = cl[0]; x = s
            for _ in range(200):
                o = m.out(x)
                if BAD(o): break
                if GOAL(o): ok += 1; break
                oi = oid.get(o)
                if oi is None or not seen[k, oi]: cmd = 0
                else: cmd = CMDS[o_[k, oi]]; k = nx[k, oi]
                x = m.delta(x, cmd)
        return ok / len(m.starts)
    cl = np.zeros(NH, int); res = {1: succ(cl, 1)}; prev = None
    for K in range(2, Kmax + 1):
        bad = np.bincount(cl[eh], weights=mism(cl, K - 1).astype(float), minlength=K - 1); best = None
        for rs in range(tries):
            r = np.random.RandomState(rs); cand = cl.copy(); tgt = int(np.argsort(-bad)[rs % min(3, K - 1)]) if rs else int(bad.argmax()); idx = np.where(cl == tgt)[0]
            if len(idx) < 2: continue
            a, b = HV[r.choice(idx, 2, replace=False)]; side = ((HV[idx] - b) ** 2).sum(1) < ((HV[idx] - a) ** 2).sum(1); cand[idx[side]] = K - 1
            cand = lloyd(cand, K); sc = (succ(cand, K), 1 - mism(cand, K).mean())
            if best is None or sc > best[0]: best = (sc, cand)
        if best is None: best = (prev or (0, 0), cl.copy())
        if prev is not None and best[0] < prev: best = (prev, cl.copy())
        prev = best[0]; cl = best[1]; res[K] = best[0][0] if isinstance(best[0], tuple) else succ(cl, K)
    return res
out["gru"] = {}; out["PK"] = {}
for j, m in TEST.items():
    out["gru"][j] = gru_run(P, m); out["PK"][j] = extract(m)
print("done", round(time.time() - t0), "s", flush=True)
os.makedirs("results_margin/seq", exist_ok=True); json.dump(out, open(f"results_margin/seq/ref_{GS}.json", "w"))
