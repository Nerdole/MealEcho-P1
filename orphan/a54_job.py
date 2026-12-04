"""Addendum 54 (D1) : preservation comportementale. usage: python -m orphan.a54_job SEED -> results_margin/orphan/a54_{SEED}.json"""
import sys, json, dataclasses, glob, multiprocessing as mp
from .backends.relay6_backend import GRUPolicy
from .backends.relay6_env import relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .verify.bundle import controller_to_json
from .scope import reach
CAP = 120; HOR = 80
def gru_out(pol, env, x):
    h = pol.initial()
    for _ in range(HOR):
        o = env.out(x)
        if env.is_bad(o): return 0
        if env.is_goal(o): return 1
        c, h, _l = pol.step(h, o); x = env.delta(x, c)
    return 0
def ctl_out(cd, env, x):
    oid = {tuple(o): i for i, o in enumerate(cd["obs"])}; st = cd["initial_state"]
    for _ in range(HOR):
        o = env.out(x)
        if env.is_bad(o): return 0
        if env.is_goal(o): return 1
        if o not in oid: c = 0
        else: oi = oid[o]; c = cd["cmd"][st][oi]; st = cd["nxt"][st][oi]
        x = env.delta(x, c)
    return 0
def evalset(pol, cd, env, X):
    g = [gru_out(pol, env, x) for x in X]; c = [ctl_out(cd, env, x) for x in X]; n = len(X)
    return dict(n=n, gru=sum(g) / n, ctl=sum(c) / n, agree=sum(a == b for a, b in zip(g, c)) / n, c_only=sum(1 for a, b in zip(g, c) if b and not a), g_only=sum(1 for a, b in zip(g, c) if a and not b))
def run(S):
    ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
    rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
    el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
    a52 = {(x["inst"], x["theta"]): x for x in json.load(open(f"results_margin/orphan/a52_{S}_S1.json"))}
    def S1of(m): return [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]
    models = {i: extract_model(pol, dataclasses.replace(relay6_env(501 + i)[0], starts=S1of(relay6_env(501 + i)[1]))) for i in el}; TH = {0.0: theta_from_quantile(list(models.values()), 0.0), 0.25: theta_from_quantile(list(models.values()), 0.25)}
    out = []; ctx = mp.get_context("fork")
    for row in ref["rows"]:
        i = row["inst"]; env0, m = relay6_env(501 + i); S0 = list(env0.starts); S1 = S1of(m); U = [s for s in m.states if s[4] == 0]; E1 = [s for s in S1 if s not in set(S0)]; EH = [u for u in U if u not in set(S1)]
        for key, q in (("t0", 0.0), ("q25", 0.25)):
            rec = dict(S=S, inst=i, theta=key)
            cd0 = json.load(open(f"results_margin/orphan/bundles/b{S}_{i}_{key}/controller.json")); rec["S0x"] = dict(E0=evalset(pol, cd0, env0, S0), E1=evalset(pol, cd0, env0, E1), EH=evalset(pol, cd0, env0, EH))
            if not a52[(i, key)]["computed"]: rec["S1x"] = None; out.append(rec); continue
            Qu = ctx.Queue()
            def child(Qu=Qu, mod=models[i], th=TH[q]): Qu.put(minimal_controller(mod, th))
            pr = ctx.Process(target=child); pr.start(); pr.join(CAP)
            if pr.is_alive(): pr.kill(); pr.join(); rec["S1x"] = "timeout"; out.append(rec); continue
            cx, ctrl = Qu.get(timeout=30); cd1 = controller_to_json(ctrl); det = {tuple(x) for x in cd1["determined"]}; M = set()
            for x in U:
                cells, unk = reach(cd1, env0, [x])
                if not unk and not (cells - det): M.add(x)
            rec["repro_M"] = sorted(map(list, M)) == a52[(i, key)]["M"]; rec["S1x"] = dict(E1p=evalset(pol, cd1, env0, S1), EH=evalset(pol, cd1, env0, EH))
            out.append(rec)
    json.dump(out, open(f"results_margin/orphan/a54_{S}.json", "w")); print("done", S, len(out), flush=True)
if __name__ == "__main__": run(int(sys.argv[1]))
