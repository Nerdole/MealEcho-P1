"""Addendum 26, critere 4 corrige : meme source, meme nom, deux repertoires differents, objets et ELF identiques. usage: python -m orphan.det_m4 SEED"""
import sys, json, tempfile
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile, relaxed_edges_random
from .compilation.c import generate_c
from .target.cortexm import build, sha_file
S = int(sys.argv[1]); ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
models = {i: extract_model(pol, relay6_env(501 + i)[0]) for i in el}; TH = {q: theta_from_quantile(list(models.values()), q) for q in (0.0, 0.10, 0.25, 0.50)}
d1, d2 = tempfile.mkdtemp(), tempfile.mkdtemp(); ok = n = 0
for row in ref["rows"]:
    i = row["inst"]
    for key, r in row["res"].items():
        kind, q = key.split("_"); q = float(q); Es = relaxed_edges_random(models[i], r["nrelax"], S, i) if kind == "control" else None
        cx, ctrl = minimal_controller(models[i], TH[q], Es=Es); name = f"m4_{S}_{i}_{key.replace('.', '')}"; src = generate_c(ctrl, name)
        a, _ = build(src, name, d1); b, _ = build(src, name, d2); n += 1; ok += (a is not None and b is not None and sha_file(a[0]) == sha_file(b[0]) and sha_file(a[1]) == sha_file(b[1]))
print("det", S, ok, "/", n, flush=True)
