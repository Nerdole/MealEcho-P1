"""Construit les paquets d'Addendum 27. usage: python -m orphan.make_bundles SEED"""
import sys, json, tempfile, subprocess
from .backends.relay6_backend import GRUPolicy
from .backends.relay6_env import relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile, relaxed_edges
from .analysis.function import evaluate_controller
from .compilation.c import generate_c
from .target.cortexm import build, sizes, Target, CFLAGS
from .verify.bundle import write_bundle
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); npz = f"results_margin/rl18/gru_{S}.npz"; pol = GRUPolicy(npz)
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
models = {i: extract_model(pol, relay6_env(501 + i)[0]) for i in el}; TH = {q: theta_from_quantile(list(models.values()), q) for q in (0.0, 0.25)}
tool = subprocess.run(["clang", "--version"], capture_output=True, text=True).stdout.splitlines()[0]; wd = tempfile.mkdtemp(); n = 0
for row in ref["rows"]:
    i = row["inst"]; env = relay6_env(501 + i)[0]
    for key, q in (("t0", 0.0), ("q25", 0.25)):
        cx, ctrl = minimal_controller(models[i], TH[q]); name = f"b{S}_{i}_{key}"; fn = evaluate_controller(ctrl, env).value; Es = relaxed_edges(models[i], TH[q])
        res, _ = build(generate_c(ctrl, name), name, wd); sz = sizes(res[1]); Tg = Target(res[1], name); O = len(ctrl.obs_ids); maxn = max(Tg.step(k, o)[2] for k in range(ctrl.n_states) for o in range(O + 3))
        claims = dict(K=cx.value, n_commands=models[i].n_commands, succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], closure_status="CERTIFIED_REACHABLE_COMPLETE" if fn["touch"] == 0 else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN",
                      thumb_text=sz.get(".text", 0), thumb_rodata=sz.get(".rodata", 0), ram_static=sz.get(".data", 0) + sz.get(".bss", 0), thumb_max_instr=maxn, cflags=CFLAGS, toolchain=tool, theta=TH[q], generalization="NOT_TESTED")
        write_bundle(f"results_margin/orphan/bundles/{name}", name, ctrl, models[i], Es, 501 + i, claims, npz); n += 1
print("done", S, n, flush=True)
