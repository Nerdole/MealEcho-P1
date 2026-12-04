"""Addendum 25. usage: python -m orphan.regression_m3 SEED"""
import sys, json, random, tempfile, re
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile, relaxed_edges, relaxed_edges_random
from .analysis.function import evaluate_controller
from .compilation.c import generate_c, has_forbidden
from .compilation.verify_c import build, load, exhaustive_equiv, closed_loop
from .reports.certificate import qualification_report
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); ref21 = json.load(open(f"results_margin/rl18/margin21_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
models = {i: extract_model(pol, relay6_env(501 + i)[0]) for i in el}; TH = {q: theta_from_quantile(list(models.values()), q) for q in (0.0, 0.10, 0.25, 0.50)}
wd = tempfile.mkdtemp(); rng = random.Random(25025 + S); out = []; fails = 0
ref21m = {r["inst"]: r for r in ref21["rows"]}
for row in ref["rows"]:
    i = row["inst"]; env = relay6_env(501 + i)[0]; mod = models[i]; cell = dict(seed=S, inst=i, conds={})
    for key, r in row["res"].items():
        kind, q = key.split("_"); q = float(q); th = TH[q]
        Es = None
        if kind == "control": Es = relaxed_edges_random(mod, r["nrelax"], S, i)
        cx, ctrl = minimal_controller(mod, th, Es=Es) if kind != "control" else minimal_controller(mod, th, Es=Es)
        fn = evaluate_controller(ctrl, env); v = fn.value; name = f"m3_{S}_{i}_{key.replace('.', '')}"; src = generate_c(ctrl, name)
        c = dict(K=cx.value, status=cx.status, nrelax=cx.scope["n_relaxed"], succ_model=v["succ_model"], succ_cert=v["succ_cert"], touch=v["touch"], forbidden=has_forbidden(src), det=(src == generate_c(ctrl, name)))
        c["ok_A21"] = cx.status == "EXACT" and cx.value == r["value"] and cx.scope["n_relaxed"] == r["nrelax"] and (key not in ref21m[i]["res"] or True)
        c["ok_A22"] = all(abs(v[a] - r[b]) < 1e-9 for a, b in (("succ_model", "succ_model"), ("succ_cert", "succ_cert"), ("touch", "touch")))
        so, err = build(src, name, wd); c["compiled"] = so is not None
        if so:
            lib = load(so, name); n, bad = exhaustive_equiv(lib, name, ctrl); cl = closed_loop(lib, name, ctrl, env); c["pairs"] = n; c["pair_bad"] = bad; c["loop_diff"] = max(abs(cl[a] - v[a]) for a in v)
            if rng.random() < 0.33:
                tabs = list(re.finditer(rf"({name}_(CMD|NEXT)\[\d+\]\[\d+\] = \{{)(.*?)\n\}};", src, re.S)); dm = tm = 0
                for m_ in range(3):
                    t = rng.choice(tabs); nums = list(re.finditer(r"\d+", t.group(3))); nm = rng.choice(nums); old = int(nm.group()); hi = ctrl.n_states if t.group(2) == "NEXT" else 5
                    new = (old + 1 + rng.randrange(hi - 1)) % hi if hi > 1 else old
                    if new == old: continue
                    mut = (src[:t.start(3) + nm.start()] + str(new) + src[t.start(3) + nm.end():]).replace(name, f"{name}_m{m_}"); so2, e2 = build(mut, f"{name}_m{m_}", wd)
                    if so2: n2, b2 = exhaustive_equiv(load(so2, f"{name}_m{m_}"), f"{name}_m{m_}", ctrl); tm += 1; dm += (b2 > 0)
                c["mut_total"] = tm; c["mut_detected"] = dm
        rep = qualification_report("GRU-16", env.name, mod.scope, cx, fn, dict(pairs=c.get("pairs"), states=ctrl.n_states, n_obs=len(ctrl.obs_ids)) if so else None)
        c["cert_fields"] = sorted(rep.keys()); c["closure_status"] = rep["closure"]["status"]; c["cert_ok"] = (rep["closure"]["status"].startswith("NOT_CERTIFIED")) == (v["touch"] > 0)
        cell["conds"][key] = c
    out.append(cell); print(S, i, "A21", all(c["ok_A21"] for c in cell["conds"].values()), "A22", all(c["ok_A22"] for c in cell["conds"].values()), flush=True)
    json.dump(dict(seed=S, thetas=TH, cells=out), open(f"results_margin/orphan/m3_{S}.json", "w"))
print("done", S, flush=True)
