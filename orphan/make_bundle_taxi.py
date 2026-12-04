"""Addendum 43. usage: python -m orphan.make_bundle_taxi SEED  (partage principal B, controleur extrait sur les departs d'entrainement)"""
import sys, json, tempfile, subprocess, time
from .backends.gru_generic import GenericGRUPolicy
from .backends.taxi_env_backend import taxi_env, taxi_featurize
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, relaxed_edges
from .analysis.function import evaluate_controller
from .compilation.c import generate_c
from .target.cortexm import build, sizes, Target, CFLAGS
from .verify.bundle import write_bundle
S = int(sys.argv[1]); SPL = sys.argv[2] if len(sys.argv) > 2 else "B"; npz = f"results_margin/taxi/gru_{SPL}_{S}.npz"; env = taxi_env("train" + SPL); pol = GenericGRUPolicy(npz, taxi_featurize, 6)
t0 = time.time(); model = extract_model(pol, env); tool = subprocess.run(["clang", "--version"], capture_output=True, text=True).stdout.splitlines()[0]; wd = tempfile.mkdtemp()
cx, ctrl = minimal_controller(model, 0.0, timeout=300); name = f"taxi_{SPL}_{S}"
if cx.status != "EXACT": print(json.dumps(dict(seed=S, status=cx.status, lb=cx.lower_bound, n_hidden=model.n_hidden, secs=round(time.time() - t0, 1)))); sys.exit(0)
fn = evaluate_controller(ctrl, env).value; Es = relaxed_edges(model, 0.0); res, _ = build(generate_c(ctrl, name), name, wd); sz = sizes(res[1]); Tg = Target(res[1], name); O = len(ctrl.obs_ids)
maxn = max(Tg.step(k, o)[2] for k in range(ctrl.n_states) for o in range(O + 3))
claims = dict(K=cx.value, n_commands=6, succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], closure_status="CERTIFIED_REACHABLE_COMPLETE" if fn["touch"] == 0 else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN",
              thumb_text=sz.get(".text", 0), thumb_rodata=sz.get(".rodata", 0), ram_static=sz.get(".data", 0) + sz.get(".bss", 0), thumb_max_instr=maxn, cflags=CFLAGS, toolchain=tool, theta=0.0, generalization="NOT_TESTED")
write_bundle(f"results_margin/taxi/bundles/{name}", name, ctrl, model, Es, None, claims, npz, env_spec=dict(backend="taxi", idx=(0 if SPL == "B" else 2)))
print(json.dumps(dict(seed=S, status="EXACT", K=cx.value, n_hidden=model.n_hidden, n_obs=O, succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], flash=sz.get(".text", 0) + sz.get(".rodata", 0), max_instr=maxn, secs=round(time.time() - t0, 1))))
