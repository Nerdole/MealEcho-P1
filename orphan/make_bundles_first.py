"""Addendum 42. usage: python -m orphan.make_bundles_first GRUSEED  (instance idx 3 = first N=24, variante t0 seulement ; meme chaine que make_bundles_seq)"""
import sys, json, tempfile, subprocess
from .backends.gru_generic import GenericGRUPolicy
from .backends.seqmem2_env import seqmem2_env, seqmem2_featurize
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, relaxed_edges
from .analysis.function import evaluate_controller
from .compilation.c import generate_c
from .target.cortexm import build, sizes, Target, CFLAGS
from .verify.bundle import write_bundle
S = int(sys.argv[1]); I = 3; npz = f"results_margin/seq2/gru_{S}.npz"; ref = json.load(open(f"results_margin/seq2/exact_{S}.json")); pol = GenericGRUPolicy(npz, seqmem2_featurize, 2)
env = seqmem2_env(I)[0]; model = extract_model(pol, env); tool = subprocess.run(["clang", "--version"], capture_output=True, text=True).stdout.splitlines()[0]; wd = tempfile.mkdtemp()
cx, ctrl = minimal_controller(model, 0.0, timeout=300); name = f"s{S}_{I}_t0"
if cx.status != "EXACT": print(json.dumps(dict(seed=S, status=cx.status, lb=cx.lower_bound))); sys.exit(0)
fn = evaluate_controller(ctrl, env).value; Es = relaxed_edges(model, 0.0); res, _ = build(generate_c(ctrl, name), name, wd); sz = sizes(res[1]); Tg = Target(res[1], name); O = len(ctrl.obs_ids)
maxn = max(Tg.step(k, o)[2] for k in range(ctrl.n_states) for o in range(O + 3))
claims = dict(K=cx.value, n_commands=2, succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], closure_status="CERTIFIED_REACHABLE_COMPLETE" if fn["touch"] == 0 else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN",
              thumb_text=sz.get(".text", 0), thumb_rodata=sz.get(".rodata", 0), ram_static=sz.get(".data", 0) + sz.get(".bss", 0), thumb_max_instr=maxn, cflags=CFLAGS, toolchain=tool, theta=0.0, generalization="NOT_TESTED")
write_bundle(f"results_margin/orphan/bundles_seq/{name}", name, ctrl, model, Es, None, claims, npz, env_spec=dict(backend="seqmem2", idx=I, which="test"))
print(json.dumps(dict(seed=S, status="EXACT", K=cx.value, K_stored=ref[str(I)]["K_fid"], succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], n_states=ctrl.n_states, max_instr=maxn)))
