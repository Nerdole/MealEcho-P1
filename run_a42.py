import sys, json, numpy as np
sys.path.insert(0, ".")
from seqmem2 import TASKS
from orphan.audit.transfer import GRU, Ctrl
from orphan.audit.batch import gru_batch
R = "results_margin/orphan"; NP = 64; SEEDS = [0, 101, 109, 110, 113, 116]; tau = {int(k): v["tau"] for k, v in json.load(open(f"{R}/a41_monitor.json")).items() if k != "summary"}
def ctrl_cmds(c, S):
    B, N = S.shape; tid = TASKS.index("first"); k = np.full(B, c.k0, dtype=np.int64); cmdT = np.array(c.cmd); nxtT = np.array(c.nxt); U = np.zeros((B, N), dtype=np.int64); touched = np.zeros(B, bool)
    oi = {b: c.obs.get((tid, b, 0)) for b in (0, 1)}
    for t in range(N):
        bits = S[:, t]; k2 = k.copy()
        for b in (0, 1):
            m = bits == b
            if oi[b] is None: touched |= m; continue
            U[m, t] = cmdT[k[m], oi[b]]; k2[m] = nxtT[k[m], oi[b]]; touched[m] |= np.array([(int(kk), oi[b]) not in c.det for kk in k[m]]) if m.any() else False
        k = k2
    return U, touched
def wilson(k, n):
    p = k / n; z = 1.96; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return [float(c - h), float(c + h)]
out = {}
for S in SEEDS:
    ver = json.load(open(f"{R}/a42/verify_{S}.json")); r = dict(verify=ver["verdict"])
    g = GRU(S); Sm = np.random.default_rng(396000 + S).integers(0, 2, (20000, NP)); b = gru_batch(g.P, "first", Sm); T = np.arange(NP)[None, :]
    risk = b["alive"] & (b["req"] >= 0) & (T >= 5); M = b["mar"]; Z = np.full(M.shape, np.inf)
    for t in range(5, NP): Z[:, t] = M[:, t - 5:t].min(axis=1)
    alarm = (Z < tau[S]) & risk; latch = np.maximum.accumulate(alarm, axis=1)
    c = Ctrl(f"{R}/bundles_a42/s{S}_3_t0"); U, touched = ctrl_cmds(c, Sm); Rq = b["req"]; cons = Rq >= 0
    ex = np.where(latch, U, b["cmd"]); sys_ok = ~((cons & (ex != Rq)).any(axis=1)); ctrl_ok = ~((cons & (U != Rq)).any(axis=1)); gru_ok = b["success"]
    fail = ~gru_ok; nf = int(fail.sum()); healthy = gru_ok
    r.update(tau=tau[S], test_fail_streams=nf, gru_success=float(gru_ok.mean()), ctrl_success=float(ctrl_ok.mean()), sys_success=float(sys_ok.mean()), sys_fail_streams=int((~sys_ok).sum()), sys_success_ci=wilson(int(sys_ok.sum()), 20000),
             switched_streams=float(latch[:, -1].mean()), healthy_switched=float(latch[healthy, -1].mean()), steps_under_ctrl=float(latch.mean()), ctrl_touched=float(touched.mean()), sys_fail_after_miss=int((~sys_ok & ~latch.any(axis=1)).sum()))
    if nf < 50: r["status"] = "non evaluable (< 50 flux en echec)"
    else:
        r["status"] = "evalue"; r["ok"] = bool(r["sys_success"] >= 0.999 and r["sys_success"] > r["gru_success"] and r["healthy_switched"] <= 0.10)
    out[S] = r; print(S, r, flush=True)
ev = [r for r in out.values() if r["status"] == "evalue" and r["verify"] == "PASS"]; out["summary"] = dict(evaluable=len(ev), ok=sum(r["ok"] for r in ev), verdict=("non concluant" if len(ev) < 3 else ("SUCCES" if sum(r["ok"] for r in ev) >= 2 / 3 * len(ev) else "ECHEC")))
json.dump(out, open(f"{R}/a42_system.json", "w"), indent=1); print(out["summary"])
