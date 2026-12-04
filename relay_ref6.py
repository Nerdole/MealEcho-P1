"""Addendum 15: reference minimality on relay6.  usage: python relay_ref6.py COND SEED  (COND in full|mid|min)"""
import sys, os, json, time, collections, threading
import numpy as np, jax, jax.numpy as jnp, optax
from pysat.solvers import Glucose4
from relay6 import build, make_instance, CMDS, GOAL, BAD, featurize
from bounded_synth_sat import k_bounded
COND, GS = sys.argv[1], int(sys.argv[2]); LEVEL = COND; H = 16; G = 16; T = 40
TRAIN = [make_instance(s) for s in range(10000, 10150)]; SEEN = TRAIN[:12]; HELD = [make_instance(s) for s in range(501, 525)]; CRIT = [make_instance(s) for s in range(9200, 9210)]
cmi = {c: i for i, c in enumerate(CMDS)}; FZ = featurize; NIN = len(FZ(TRAIN[0].out(TRAIN[0].starts[0])))
def groups(m):
    return m.need if COND == "min" else (min(m.C, m.need + 1) if COND == "mid" else m.C)
def ref_best(m):
    J = m.L + 1; g = groups(m); b = {}
    for st in m.states:
        p, c, w, la, f = st
        if f: continue
        if p < J: b[st] = 0; continue
        k = c % g; cand = [k + 1 + g * i for i in range(m.C) if k + 1 + g * i <= m.C]
        b[st] = cand.index(la) + 1 < len(cand) and cand[cand.index(la) + 1] or cand[0] if la in cand else cand[0]
    return b
best_of = {id(m): ref_best(m) for m in TRAIN + HELD + CRIT}
def init(key):
    k = jax.random.split(key, 6); sc = 0.4
    return dict(Wz=jax.random.normal(k[0], (NIN, H)) * sc, Wr=jax.random.normal(k[1], (NIN, H)) * sc, Wn=jax.random.normal(k[2], (NIN, H)) * sc,
                Uz=jax.random.normal(k[3], (H, H)) * sc / 2, Ur=jax.random.normal(k[4], (H, H)) * sc / 2, Un=jax.random.normal(k[5], (H, H)) * sc / 2,
                bz=jnp.zeros(H), br=jnp.zeros(H), bn=jnp.zeros(H), Wo=jax.random.normal(jax.random.PRNGKey(7 + GS), (H, 5)) * 0.3, bo=jnp.zeros(5))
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

t0 = time.time(); CKP = f"results_margin/ref6/ck_{COND}_{GS}.npz"
if os.path.exists(CKP):
    z = dict(np.load(CKP)); l = float(z.pop("_loss")); P = {k: np.array(v, dtype=np.float64) for k, v in z.items()}; print(LEVEL, GS, "resumed from checkpoint, loss", round(l, 4), flush=True)
else:
    p = init(jax.random.PRNGKey(GS)); data = data_from(TRAIN); p, l = fit(p, data, 1000)
    for rnd in range(3): data += data_from(TRAIN, Pn(p)); p, l = fit(p, data, 500)
    P = Pn(p); np.savez(CKP, _loss=np.array(l), **P); print(LEVEL, GS, "final loss", round(l, 4), round(time.time() - t0), "s", flush=True)
def gstep2(h, o): return gstep_idx(P, h, o)
def gstep_idx(P, h, o):
    c, h2 = gstep(P, h, o); return cmi[c], h2
def tf_acc(m):
    b = best_of[id(m)]; good = tot = 0
    for s0 in m.starts:
        h = np.zeros(H); x = s0
        for _ in range(60):
            o = m.out(x)
            if BAD(o) or GOAL(o): break
            c, h = gstep(P, h, o); good += int(c == b[x]); tot += 1; x = m.delta(x, b[x])
    return good / tot
def cue_dep(m):
    firsts = []
    for s in m.starts:
        h = np.zeros(H); x = s; first = None
        for _ in range(60):
            o = m.out(x)
            if BAD(o) or GOAL(o): break
            c, h = gstep(P, h, o)
            if o[0] == m.L + 1 and first is None: first = c
            x = m.delta(x, c)
        firsts.append(first)
    return len(set(firsts)) > 1
def solvable(E, nh, no, K, timeout=120):
    NC = len(CMDS); nv = [0]
    def new(): nv[0] += 1; return nv[0]
    x = [[new() for _ in range(K)] for _ in range(nh)]; cm = [[[new() for _ in range(NC)] for _ in range(no)] for _ in range(K)]; nx = [[[new() for _ in range(K)] for _ in range(no)] for _ in range(K)]
    s = Glucose4(); add = s.add_clause
    def eo(v):
        add(v); [add([-v[a], -v[b]]) for a in range(len(v)) for b in range(a + 1, len(v))]
    for n in range(nh): eo(x[n])
    for k in range(K):
        for o in range(no): eo(cm[k][o]); eo(nx[k][o])
    add([x[0][0]])
    for (n, o, c, n2) in E:
        for k in range(K):
            add([-x[n][k], cm[k][o][c]])
            for k2 in range(K): add([-x[n][k], -nx[k][o][k2], x[n2][k2]])
    timer = threading.Timer(timeout, lambda: s.interrupt()); timer.start(); r = s.solve_limited(expect_interrupt=True); timer.cancel(); s.delete(); return r
def edges(m):
    hid = {tuple(np.zeros(H)): 0}; oid = {}; E = set(); ok = 0; worst = 0
    def hx(h):
        k = tuple(h)
        if k not in hid: hid[k] = len(hid)
        return hid[k]
    for s in m.starts:
        h = np.zeros(H); x = s
        for t in range(200):
            o = m.out(x)
            if BAD(o): break
            if GOAL(o): ok += 1; worst = max(worst, t); break
            c, h2 = gstep(P, h, o); E.add((hx(h), oid.setdefault(o, len(oid)), cmi[c], hx(h2))); h = h2; x = m.delta(x, c)
    return sorted(E), len(hid), len(oid), ok / len(m.starts), worst
def measure(ms, name):
    rows = []
    for m in ms:
        E, nh, no, pg, worst = edges(m); kf = 12
        for K in range(1, 9):
            r = solvable(E, nh, no, K)
            if r: kf = K; break
            if r is None: break
        try: kh, _ = k_bounded(m, m.starts, 30, 6, GOAL, BAD, timeout=120)
        except Exception: kh = None
        rows.append(dict(C=m.C, L=m.L, R=m.R, tf=tf_acc(m), cue=bool(cue_dep(m)), P_GRU=pg, worst=worst, K_fid=kf, K_H=kh if isinstance(kh, int) else None))
    return rows
res = dict(cond=COND, seed=GS, loss=float(l), crit=float(np.mean([gru_run(P, m) for m in CRIT])), seen=measure(SEEN, "seen"), held=measure(HELD, "held"))
json.dump(res, open(f"results_margin/ref6/{COND}_{GS}.json", "w")); print("done", round(time.time() - t0), "s", flush=True)
