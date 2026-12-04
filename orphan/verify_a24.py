"""Addendum 24. usage: python -m orphan.verify_a24 SEED"""
import sys, json, random, tempfile, re
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .analysis.function import evaluate_controller
from .compilation.c import generate_c, sha, has_forbidden
from .compilation.verify_c import build, load, exhaustive_equiv, closed_loop
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
models = {i: extract_model(pol, relay6_env(501 + i)[0]) for i in el}; theta25 = theta_from_quantile(list(models.values()), 0.25)
out = []; wd = tempfile.mkdtemp(); rng = random.Random(24024 + S)
for row in ref["rows"]:
    i = row["inst"]; env = relay6_env(501 + i)[0]
    for key, th in (("t0", 0.0), ("q25", theta25)):
        cx, ctrl = minimal_controller(models[i], th); name = f"c{S}_{i}_{key}"; src = generate_c(ctrl, name)
        rec = dict(seed=S, inst=i, key=key, states=ctrl.n_states, n_obs=len(ctrl.obs_ids), det=(src == generate_c(ctrl, name) and sha(src) == sha(generate_c(ctrl, name))), forbidden=has_forbidden(src))
        so, err = build(src, name, wd); rec["compiled"] = so is not None
        if so:
            lib = load(so, name); n, bad = exhaustive_equiv(lib, name, ctrl); rec["pairs"] = n; rec["pair_mismatch"] = bad
            cl = closed_loop(lib, name, ctrl, env); py = evaluate_controller(ctrl, env).value; rec["loop_diff"] = max(abs(cl[k] - py[k]) for k in py)
            # mutants (contrôle négatif) : 3 mutants sur 1 controleur sur 3
            if rng.random() < 0.35:
                tabs = list(re.finditer(rf"({name}_(CMD|NEXT)\[\d+\]\[\d+\] = \{{)(.*?)\n\}};", src, re.S)); det_m = 0; tot_m = 0
                for m_ in range(3):
                    t = rng.choice(tabs); body = t.group(3); nums = list(re.finditer(r"\d+", body)); nm = rng.choice(nums); old = int(nm.group())
                    hi = (ctrl.n_states if t.group(2) == "NEXT" else 5); new = (old + 1 + rng.randrange(hi - 1)) % hi if hi > 1 else old
                    if new == old: continue
                    mut = src[:t.start(3) + nm.start()] + str(new) + src[t.start(3) + nm.end():]
                    nme = f"{name}_m{m_}"; mut = mut.replace(name, nme); so2, e2 = build(mut, nme, wd)
                    if so2: lib2 = load(so2, nme); n2, b2 = exhaustive_equiv(lib2, nme, ctrl); tot_m += 1; det_m += (b2 > 0)
                rec["mut_total"] = tot_m; rec["mut_detected"] = det_m
        out.append(rec); print(rec, flush=True)
json.dump(out, open(f"results_margin/orphan/verify_a24_{S}.json", "w")); print("done", S, len(out), flush=True)
