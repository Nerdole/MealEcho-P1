"""Regression Addendum 23. usage: python -m orphan.regression_a22 SEED"""
import sys, json
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .analysis.function import evaluate_controller
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
models = {i: extract_model(pol, relay6_env(501 + i)[0]) for i in el}; theta25 = theta_from_quantile(list(models.values()), 0.25)
print("theta25", theta25, "ref", ref["thetas"]["0.25"], flush=True); bad = 0; n = 0
for row in ref["rows"]:
    i = row["inst"]; env = relay6_env(501 + i)[0]; n += 1
    for key, th in (("margin_0.0", 0.0), ("margin_0.25", theta25)):
        cx, ctrl = minimal_controller(models[i], th); fn = evaluate_controller(ctrl, env) if ctrl else None; r = row["res"][key]; v = fn.value if fn else {}
        okk = cx.status == "EXACT" and cx.value == r["value"] and abs(v["succ_model"] - r["succ_model"]) < 1e-9 and abs(v["succ_cert"] - r["succ_cert"]) < 1e-9 and abs(v["touch"] - r["touch"]) < 1e-9
        if not okk: bad += 1; print("MISMATCH", S, i, key, cx.to_dict() if cx else None, v, r)
    print(S, i, "ok" if not bad else "bad", flush=True)
print("done", S, "cells", n, "mismatches", bad, flush=True)
