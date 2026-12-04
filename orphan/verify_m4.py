"""Addendum 26. usage: python -m orphan.verify_m4 SEED"""
import sys, json, tempfile, numpy as np
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile, relaxed_edges_random
from .analysis.function import evaluate_controller
from .compilation.c import generate_c
from .target.cortexm import build, sha_file, sizes, disasm_flags, undefined_symbols, Target
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); npz = f"results_margin/rl18/gru_{S}.npz"; pol = GRUPolicy(npz)
gru_bytes = sum(np.load(npz)[k].size for k in ("Wz", "Wr", "Wn", "Uz", "Ur", "Un", "bz", "br", "bn", "Wo", "bo")) * 4
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
models = {i: extract_model(pol, relay6_env(501 + i)[0]) for i in el}; TH = {q: theta_from_quantile(list(models.values()), q) for q in (0.0, 0.10, 0.25, 0.50)}
wd = tempfile.mkdtemp(); out = []
def closed_loop(T, ctrl, env, horizon=80):
    ok = cert = touch = 0
    for s in env.starts:
        st = T.initial(); x = s; touched = False; succ = False
        for _ in range(horizon):
            o = env.out(x)
            if env.is_bad(o): break
            if env.is_goal(o): succ = True; break
            if o not in ctrl.obs_ids: touched = True; c = 0
            else:
                oi = ctrl.obs_ids[o]
                if (st, oi) not in ctrl.determined: touched = True
                c, st, _ = T.step(st, oi)
            x = env.delta(x, c)
        ok += succ; cert += (succ and not touched); touch += touched
    n = len(env.starts); return dict(succ_model=ok / n, succ_cert=cert / n, touch=touch / n)
for row in ref["rows"]:
    i = row["inst"]; env = relay6_env(501 + i)[0]; mod = models[i]
    for key, r in row["res"].items():
        kind, q = key.split("_"); q = float(q); Es = relaxed_edges_random(mod, r["nrelax"], S, i) if kind == "control" else None
        cx, ctrl = minimal_controller(mod, TH[q], Es=Es); fn = evaluate_controller(ctrl, env).value; name = f"m4_{S}_{i}_{key.replace('.', '')}"; src = generate_c(ctrl, name)
        res, err = build(src, name, wd); rec = dict(seed=S, inst=i, key=key, states=ctrl.n_states, n_obs=len(ctrl.obs_ids), built=res is not None)
        if res:
            res2, _ = build(src, name + "b", wd); import filecmp
            o1 = res[0]; rec["det"] = bool(res2) and open(res[0], "rb").read().replace(name.encode(), b"X") == open(res2[0], "rb").read().replace((name + "b").encode(), b"X")
            sz = sizes(res[1]); rec["text"] = sz.get(".text", 0); rec["rodata"] = sz.get(".rodata", 0); rec["flash"] = rec["text"] + rec["rodata"]; rec["ram_static"] = sz.get(".data", 0) + sz.get(".bss", 0)
            rec.update(disasm_flags(res[1], name)); rec["undef"] = len(undefined_symbols(res[1])); rec["pred_flash"] = 2 * ctrl.n_states * len(ctrl.obs_ids) + 48; rec["gru_weight_bytes"] = gru_bytes
            T = Target(res[1], name); O = len(ctrl.obs_ids); bad = n = 0; maxn = 0
            if T.initial() != ctrl.initial_state: bad += 1
            for k in range(ctrl.n_states):
                for o in range(O + 3):
                    c, nk, ni = T.step(k, o); n += 1; maxn = max(maxn, ni); ec, en = (ctrl.cmd[(k, o)], ctrl.nxt[(k, o)]) if o < O else (0, k); bad += (c != ec or nk != en)
            rec["pairs"] = n; rec["pair_bad"] = bad; rec["max_instr"] = maxn
            cl = closed_loop(T, ctrl, env); rec["loop_diff"] = max(abs(cl[a] - fn[a]) for a in fn)
        out.append(rec)
    print(S, i, flush=True); json.dump(out, open(f"results_margin/orphan/m4_{S}.json", "w"))
print("done", S, flush=True)
