"""Addendum 25, R-A19. usage: python -m orphan.regression_a19 SEED"""
import sys, json
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/reext_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz"); out = []
for r in ref:
    mod = extract_model(pol, relay6_env(501 + r["inst"])[0]); cx, ctrl = minimal_controller(mod, 0.0, kmax=20, timeout=300)
    exp_exact = r["status"] == "resolved"
    ok = (cx.status == "EXACT" and cx.value == r["K_fid_new"]) if exp_exact else (cx.status == "CENSORED" and cx.reason == "TIMEOUT" and cx.lower_bound >= 11)
    out.append(dict(inst=r["inst"], ref=r["status"], ref_value=r["K_fid_new"], new=cx.to_dict(), ok=ok)); print(S, r["inst"], ok, cx.status, cx.value, cx.lower_bound, flush=True)
    json.dump(out, open(f"results_margin/orphan/a19_{S}.json", "w"))
print("done", S, flush=True)
