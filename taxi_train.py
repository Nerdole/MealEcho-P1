"""Addendum 43 : entrainement d'un GRU par imitation (+DAgger) sur Taxi.  usage: python taxi_train.py SEED SPLIT(B|A)"""
import sys, os, json, time
os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")
import numpy as np, jax, jax.numpy as jnp, optax
import taxi_env as T
GS = int(sys.argv[1]); SPL = sys.argv[2]; H = 16; G = 16; TT = 40; NIN = 19; NO = 6
tr, te = (T.split_pairs()[:2] if SPL == "B" else T.split()); pol, dist = T.ref_policy()
def init(key):
    k = jax.random.split(key, 6); sc = 0.4
    return dict(Wz=jax.random.normal(k[0], (NIN, H)) * sc, Wr=jax.random.normal(k[1], (NIN, H)) * sc, Wn=jax.random.normal(k[2], (NIN, H)) * sc,
                Uz=jax.random.normal(k[3], (H, H)) * sc / 2, Ur=jax.random.normal(k[4], (H, H)) * sc / 2, Un=jax.random.normal(k[5], (H, H)) * sc / 2,
                bz=jnp.zeros(H), br=jnp.zeros(H), bn=jnp.zeros(H), Wo=jax.random.normal(jax.random.PRNGKey(7 + GS), (H, NO)) * 0.3, bo=jnp.zeros(NO))
def cell(p, h, x):
    z = jax.nn.sigmoid(x @ p["Wz"] + h @ p["Uz"] + p["bz"]); r = jax.nn.sigmoid(x @ p["Wr"] + h @ p["Ur"] + p["br"])
    n = jnp.tanh(x @ p["Wn"] + r * (h @ p["Un"]) + p["bn"]); h2 = (1 - z) * n + z * h
    return h2 + jax.lax.stop_gradient(jnp.round(h2 * G) / G - h2)
def loss(p, X, Y, M):
    def step(h, x): h2 = cell(p, h, x); return h2, h2 @ p["Wo"] + p["bo"]
    _, lg = jax.lax.scan(step, jnp.zeros((X.shape[0], H)), jnp.swapaxes(X, 0, 1)); lg = jnp.swapaxes(lg, 0, 1)
    return (optax.softmax_cross_entropy_with_integer_labels(lg, Y) * M).sum() / M.sum()
def fit(p, data, steps, lr=5e-3):
    X = np.zeros((len(data), TT, NIN), np.float32); Y = np.zeros((len(data), TT), np.int32); M = np.zeros((len(data), TT), np.float32)
    for i, (os_, ys) in enumerate(data):
        L = min(TT, len(os_)); X[i, :L] = np.array(os_[:L]); Y[i, :L] = ys[:L]; M[i, :L] = 1
    X, Y, M = map(jnp.array, (X, Y, M)); opt = optax.adam(lr); st = opt.init(p); gl = jax.jit(jax.value_and_grad(loss))
    for _ in range(steps):
        l, g = gl(p, X, Y, M); u, st = opt.update(g, st); p = optax.apply_updates(p, u)
    return p, float(l)
Pn = lambda p: {k: np.array(v, dtype=np.float64) for k, v in p.items()}
sg = lambda a: 1 / (1 + np.exp(-a))
def gstep(P, h, o):
    x = np.array(T.featurize(o), dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
    n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h
    return int(np.argmax(h2 @ P["Wo"] + P["bo"])), np.round(h2 * G) / G
def data_from(starts, P=None):
    data = []
    for s0 in starts:
        h = np.zeros(H); x = (s0, "ok"); os_ = []; ys = []
        for _ in range(TT):
            o = T.out(x)
            if T.GOAL(o) or T.BAD(o): break
            os_.append(T.featurize(o)); ys.append(pol[x[0]])
            if P is None: x = T.delta(x, pol[x[0]])
            else: c, h = gstep(P, h, o); x = T.delta(x, c)
        if os_: data.append((os_, ys))
    return data
def deliver(P, starts):
    ok = 0
    for s0 in starts:
        h = np.zeros(H); x = (s0, "ok")
        for _ in range(T.CAP):
            o = T.out(x)
            if T.BAD(o): break
            if T.GOAL(o): ok += 1; break
            c, h = gstep(P, h, o); x = T.delta(x, c)
    return ok / len(starts)
t0 = time.time(); p = init(jax.random.PRNGKey(GS)); data = data_from(tr); p, l = fit(p, data, 1000)
for rnd in range(3): data += data_from(tr, Pn(p)); p, l = fit(p, data, 500)
P = Pn(p); np.savez(f"results_margin/taxi/gru_{SPL}_{GS}.npz", **P)
res = dict(seed=GS, split=SPL, loss=l, deliver_train=deliver(P, tr), deliver_test=deliver(P, te), secs=round(time.time() - t0, 1))
json.dump(res, open(f"results_margin/taxi/train_{SPL}_{GS}.json", "w")); print(res, flush=True)
