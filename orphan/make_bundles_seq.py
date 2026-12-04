"""Addendum 28. usage: python -m orphan.make_bundles_seq GRUSEED"""
import sys, json, tempfile, subprocess
from .backends.gru_generic import GenericGRUPolicy
from .backends.seqmem2_env import seqmem2_env, seqmem2_featurize
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile, relaxed_edges
from .analysis.function import evaluate_controller
from .compilation.c import generate_c
from .target.cortexm import build, sizes, Target, CFLAGS
from .verify.bundle import write_bundle
S = int(sys.argv[1]); npz = f"results_margin/seq2/gru_{S}.npz"; ref = json.load(open(f"results_margin/seq2/exact_{S}.json")); pol = GenericGRUPolicy(npz, seqmem2_featurize, 2)
models = {i: extract_model(pol, seqmem2_env(i)[0]) for i in range(12)}; TH = {0.0: 0.0, 0.25: theta_from_quantile(list(models.values()), 0.25)}
tool = subprocess.run(["clang", "--version"], capture_output=True, text=True).stdout.splitlines()[0]; wd = tempfile.mkdtemp(); recs = []
for i in range(12):
    env = seqmem2_env(i)[0]
    for key, q in (("t0", 0.0), ("q25", 0.25)):
        cx, ctrl = minimal_controller(models[i], TH[q], timeout=300); name = f"s{S}_{i}_{key}"
        if cx.status != "EXACT": recs.append(dict(seed=S, idx=i, key=key, status=cx.status, lb=cx.lower_bound)); continue
        fn = evaluate_controller(ctrl, env).value; Es = relaxed_edges(models[i], TH[q]); res, _ = build(generate_c(ctrl, name), name, wd); sz = sizes(res[1]); Tg = Target(res[1], name); O = len(ctrl.obs_ids)
        maxn = max(Tg.step(k, o)[2] for k in range(ctrl.n_states) for o in range(O + 3))
        claims = dict(K=cx.value, n_commands=2, succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], closure_status="CERTIFIED_REACHABLE_COMPLETE" if fn["touch"] == 0 else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN",
                      thumb_text=sz.get(".text", 0), thumb_rodata=sz.get(".rodata", 0), ram_static=sz.get(".data", 0) + sz.get(".bss", 0), thumb_max_instr=maxn, cflags=CFLAGS, toolchain=tool, theta=TH[q], generalization="NOT_TESTED")
        write_bundle(f"results_margin/orphan/bundles_seq/{name}", name, ctrl, models[i], Es, None, claims, npz, env_spec=dict(backend="seqmem2", idx=i, which="test"))
        recs.append(dict(seed=S, idx=i, key=key, task=ref[str(i)]["task"], N=ref[str(i)]["N"], status="EXACT", K=cx.value, K_stored=ref[str(i)]["K_fid"], succ_model=fn["succ_model"], succ_cert=fn["succ_cert"], touch=fn["touch"], flash=sz.get(".text", 0) + sz.get(".rodata", 0), max_instr=maxn, n_states=ctrl.n_states))
        print(recs[-1], flush=True)
json.dump(recs, open(f"results_margin/orphan/mkseq_{S}.json", "w")); print("done", S, len(recs), flush=True)
