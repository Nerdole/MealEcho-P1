"""Addendum 16: REINFORCE on relay6, then exact K_fid.  usage: python relay_rl.py SEED"""
import sys, os, json, time, threading
import numpy as np, jax, jax.numpy as jnp, optax
from pysat.solvers import Glucose4
from relay6 import make_instance, CMDS, GOAL, BAD, featurize
from bounded_synth_sat import k_bounded
GS = int(sys.argv[1]); H = 16; G = 16; T = 80; GAM = float(os.environ.get("RGAM", 0.98)); ITERS = int(os.environ.get("RITERS", 4000)); LR = 3e-3; TAU1 = float(os.environ.get("RTAU1", 1.0))
TR0 = int(os.environ.get("TR0", 10000)); CR0 = int(os.environ.get("CR0", 9300)); TE0 = int(os.environ.get("TE0", 501)); OUT = os.environ.get("ROUT", "rl")
TRAIN = [make_instance(s) for s in range(TR0, TR0 + 150)]; CRIT = [make_instance(s) for s in range(CR0, CR0 + 10)]; HELD = [make_instance(s) for s in range(TE0, TE0 + 24)]
cmi = {c: i for i, c in enumerate(CMDS)}; FZ = featurize; NIN = len(FZ(TRAIN[0].out(TRAIN[0].starts[0]))); NC = len(CMDS)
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

def tabulate(ms):
    Smax = max(len(m.states) for m in ms); NIN_ = NIN; Dl = np.zeros((len(ms), Smax, NC), np.int32); F = np.zeros((len(ms), Smax, NIN_), np.float32); Gl = np.zeros((len(ms), Smax), np.float32); Bd = np.zeros((len(ms), Smax), np.float32)
    ep_i = []; ep_s = []
    for i, m in enumerate(ms):
        idx = {s: k for k, s in enumerate(m.states)}
        for s, k in idx.items():
            o = m.out(s); F[i, k] = FZ(o); Gl[i, k] = float(GOAL(o)); Bd[i, k] = float(BAD(o))
            for a, c in enumerate(CMDS): Dl[i, k, a] = idx[m.delta(s, c)]
        for s0 in m.starts: ep_i.append(i); ep_s.append(idx[s0])
    return [jnp.array(x) for x in (Dl, F, Gl, Bd)], jnp.array(ep_i), jnp.array(ep_s)
def episodes(p, tab, ep_i, ep_s, key, greedy=False, tau=1.0):
    Dl, F, Gl, Bd = tab; E = ep_i.shape[0]
    def step(carry, t):
        s, h, alive, key = carry; key, k1 = jax.random.split(key)
        x = F[ep_i, s]; h2 = cell(p, h, x); logits = (h2 @ p["Wo"] + p["bo"]) / tau
        a = jnp.argmax(logits, -1) if greedy else jax.random.categorical(k1, logits)
        lp = jax.nn.log_softmax(logits); logp = jnp.take_along_axis(lp, a[:, None], 1)[:, 0]; ent = -(jnp.exp(lp) * lp).sum(-1)
        term = (Gl[ep_i, s] + Bd[ep_i, s]) > 0; act = alive & (~term); s2 = jnp.where(act, Dl[ep_i, s, a], s)
        reached = act & (Gl[ep_i, s2] > 0); nalive = act & (~((Gl[ep_i, s2] + Bd[ep_i, s2]) > 0))
        return (s2, h2, nalive, key), (jnp.where(act, logp, 0.0), jnp.where(act, ent, 0.0), reached, act)
    (_, _, _, _), (lps, ents, reached, act) = jax.lax.scan(step, (ep_s, jnp.zeros((E, H)), jnp.ones(E, bool), key), jnp.arange(T))
    tstep = jnp.argmax(reached, 0); ok = reached.any(0); ret = jnp.where(ok, GAM ** (tstep + 1.0), 0.0)
    return lps.sum(0), ents.sum(0) / jnp.maximum(act.sum(0), 1), ret, ok

tabT, eiT, esT = tabulate(TRAIN)
def rl_loss(p, key, beta, tau):
    lp, ent, ret, ok = episodes(p, tabT, eiT, esT, key, tau=tau)
    onehot = jax.nn.one_hot(eiT, len(TRAIN)); cnt = onehot.sum(0) + 1e-6; base = (onehot * ret[:, None]).sum(0) / cnt; adv = ret - base[eiT]
    return -(jax.lax.stop_gradient(adv) * lp).mean() - beta * ent.mean(), (ret.mean(), ok.mean())
t0 = time.time(); p = init(jax.random.PRNGKey(GS)); p["bo"] = p["bo"].at[0].set(1.5)
opt = optax.adam(LR); st = opt.init(p); gradf = jax.jit(jax.value_and_grad(rl_loss, has_aux=True)); key = jax.random.PRNGKey(1000 + GS)
for it in range(ITERS):
    key, k = jax.random.split(key); beta = 0.01 * max(0.0, 1.0 - it / ITERS); tau = 1.0 + (TAU1 - 1.0) * it / max(ITERS - 1, 1)
    (l, (rm, okm)), g = gradf(p, k, beta, tau); u, st = opt.update(g, st); p = optax.apply_updates(p, u)
    if it % 500 == 0 or it == ITERS - 1: print("iter", it, "return", round(float(rm), 3), "sampled success", round(float(okm), 3), round(time.time() - t0), "s", flush=True)
P = Pn(p); np.savez(f"results_margin/{OUT}/gru_{GS}.npz", **P)
def gstep2(h, o): return cmi[gstep(P, h, o)[0]], gstep(P, h, o)[1]
crit = float(np.mean([gru_run(P, m) for m in CRIT])); print("greedy CRIT success", round(crit, 3), flush=True)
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

def measure(ms):
    rows = []
    for m in ms:
        E, nh, no, pg, worst = edges(m); kf = 12
        for K in range(1, 9):
            r = solvable(E, nh, no, K)
            if r: kf = K; break
            if r is None: break
        try: kh, _ = k_bounded(m, m.starts, 30, 6, GOAL, BAD, timeout=120)
        except Exception: kh = None
        rows.append(dict(C=m.C, L=m.L, R=m.R, cue=bool(cue_dep(m)), P_GRU=pg, worst=worst, K_fid=kf, K_H=kh if isinstance(kh, int) else None))
    return rows
res = dict(seed=GS, crit=crit, held=measure(HELD)); json.dump(res, open(f"results_margin/{OUT}/rl_{GS}.json", "w")); print("done", round(time.time() - t0), "s", flush=True)
