"""Addendum 56 : controleurs a theta intermediaires (q=0.05, 0.10), extraction S1. usage: python -m orphan.a56_job SEED"""
import sys, json, dataclasses, multiprocessing as mp
from .backends.relay6_backend import GRUPolicy
from .backends.relay6_env import relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .verify.bundle import controller_to_json
from .scope import reach
from .a54_job import gru_out, ctl_out, evalset
CAP = 120
def run(S):
    ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
    rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
    el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
    def S1of(m): return [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]
    models = {i: extract_model(pol, dataclasses.replace(relay6_env(501 + i)[0], starts=S1of(relay6_env(501 + i)[1]))) for i in el}; Q = {"q05": 0.05, "q10": 0.10}; TH = {k: theta_from_quantile(list(models.values()), q) for k, q in Q.items()}; ctx = mp.get_context("fork"); out = []
    for row in ref["rows"]:
        i = row["inst"]; env0, m = relay6_env(501 + i); U = [s for s in m.states if s[4] == 0]; S1 = S1of(m); EH = [u for u in U if u not in set(S1)]
        for key in Q:
            rec = dict(S=S, inst=i, theta=key, theta_value=TH[key]); qu = ctx.Queue()
            def child(qu=qu, mod=models[i], th=TH[key]): qu.put(minimal_controller(mod, th))
            pr = ctx.Process(target=child); pr.start(); pr.join(CAP)
            if pr.is_alive(): pr.kill(); pr.join(); rec["computed"] = False; out.append(rec); continue
            cx, ctrl = qu.get(timeout=30); cd = controller_to_json(ctrl); det = {tuple(x) for x in cd["determined"]}; M = set()
            for x in U:
                cells, unk = reach(cd, env0, [x])
                if not unk and not (cells - det): M.add(x)
            rec.update(computed=True, K=cd["n_states"], ndet=len(det), covH=len([h for h in EH if h in M]) / len(EH), S1=evalset(pol, cd, env0, S1), EH=evalset(pol, cd, env0, EH)); out.append(rec)
    json.dump(out, open(f"results_margin/orphan/a56_{S}.json", "w")); print("done", S, len(out), "calculés", sum(r["computed"] for r in out), flush=True)
if __name__ == "__main__": run(int(sys.argv[1]))
