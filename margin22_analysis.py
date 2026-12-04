import json, numpy as np
from scipy.stats import wilcoxon
cells = []
for s in (0, 1, 3, 4):
    for r in json.load(open(f"results_margin/rl18/margin22_{s}.json"))["rows"]: cells.append((s, r))
print("cells", len(cells), "all EXACT:", all(x["status"] == "EXACT" for s, r in cells for x in r["res"].values()))
g = lambda r, k, f: r["res"][k][f]
p0 = [g(r, "margin_0.0", "succ_model") == 1 and g(r, "margin_0.0", "succ_cert") == 1 for s, r in cells]; print(f"P0: {sum(p0)}/{len(p0)}")
for q in (0.1, 0.25, 0.5):
    for kind in ("margin", "control"):
        k = f"{kind}_{q}"; sm = np.array([g(r, k, "succ_model") for s, r in cells]); sc = np.array([g(r, k, "succ_cert") for s, r in cells]); tc = np.array([g(r, k, "touch") for s, r in cells])
        print(f"{k}: mean succ_model {sm.mean():.3f} (=1 in {np.mean(sm == 1):.3f}) | mean succ_cert {sc.mean():.3f} (=1 in {np.mean(sc == 1):.3f}) | mean touch undetermined {tc.mean():.3f}")
print("E1 (q=.10 margin, cert=1 in >=70%):", round(np.mean([g(r, "margin_0.1", "succ_cert") == 1 for s, r in cells]), 3))
print("E2 (q=.25 margin, model=1 in >=50%):", round(np.mean([g(r, "margin_0.25", "succ_model") == 1 for s, r in cells]), 3))
key = [(s, r) for s, r in cells if g(r, "margin_0.25", "value") <= r["C"]]; print(f"E3: cells with K_fid(q=.25)<=C: {len(key)}; success_model=1 in {np.mean([g(r, 'margin_0.25', 'succ_model') == 1 for s, r in key]):.3f}; mean succ_model {np.mean([g(r, 'margin_0.25', 'succ_model') for s, r in key]):.3f}; cert=1 in {np.mean([g(r, 'margin_0.25', 'succ_cert') == 1 for s, r in key]):.3f}")
a = np.array([(g(r, "margin_0.25", "succ_cert"), g(r, "control_0.25", "succ_cert")) for s, r in cells])
try: p = wilcoxon(a[:, 0], a[:, 1], alternative="greater").pvalue
except Exception: p = float("nan")
print(f"E4 q=.25 succ_cert margin {a[:,0].mean():.3f} vs control {a[:,1].mean():.3f}; Wilcoxon p={p:.2e}")
print("per seed (q=.25 margin): succ_model mean", {s: round(float(np.mean([g(r, 'margin_0.25', 'succ_model') for ss, r in cells if ss == s])), 3) for s in (0, 1, 3, 4)}, "| cert", {s: round(float(np.mean([g(r, 'margin_0.25', 'succ_cert') for ss, r in cells if ss == s])), 3) for s in (0, 1, 3, 4)})
print("K_fid margin .25 mean over key cells vs all:", round(float(np.mean([g(r, 'margin_0.25', 'value') for s, r in cells])), 2))
