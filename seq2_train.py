"""Addendum 5: reference-policy manipulation.  usage: python relay_ref.py COND SEED   (COND in full|mid|min)"""
import sys, os, json, time, collections
import numpy as np, jax, jax.numpy as jnp, optax
import sys, os, json, time, collections
import numpy as np, jax, jax.numpy as jnp, optax
from seqmem2 import make, instances, CMDS, GOAL, BAD, featurize, MIN_STATES
GS = int(sys.argv[1]); H = 16; G = 16; T = 30; NI_ = len(instances())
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
P = Pn(p); np.savez(f"results_margin/seq2/gru_{GS}.npz", **P)

def tf_acc(P, m):
    b = ref_best(m); good = tot = 0
    for s0 in m.starts:
        h = np.zeros(H); x = s0
        for _ in range(60):
            o = m.out(x)
            if BAD(o) or GOAL(o): break
            c, h = gstep(P, h, o); good += int(c == b[x]); tot += 1; x = m.delta(x, b[x])
    return good / tot
res = dict(seed=GS, loss=l, crit_mean=float(np.mean([gru_run(P, m) for m in CRIT])), crit=[gru_run(P, m) for m in CRIT], tf_acc_crit=[tf_acc(P, m) for m in CRIT], gru_test=[gru_run(P, m) for m in TEST.values()])
print(GS, "loss", round(l, 4), "CRIT mean", round(res["crit_mean"], 3), "tf_acc", [round(a, 3) for a in res["tf_acc_crit"]], flush=True)
json.dump(res, open(f"results_margin/seq2/train_{GS}.json", "w"))
