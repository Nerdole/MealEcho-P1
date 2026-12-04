import json, numpy as np
from scipy.stats import wilcoxon
C = []
for s in (0, 1, 3, 4):
    d = json.load(open(f"results_margin/orphan/m3_{s}.json")); r21 = {r["inst"]: r for r in json.load(open(f"results_margin/rl18/margin21_{s}.json"))["rows"]}; held = json.load(open(f"results_margin/rl18/rl_{s}.json"))["held"]
    for c in d["cells"]: C.append((s, c, r21[c["inst"]], held[c["inst"]]["C"]))
allc = [v for s, c, _, _ in C for v in c["conds"].values()]; N = len(allc); print("cellules", len(C), "controleurs", N)
print("R-A21 K=margin22:", sum(v["ok_A21"] for v in allc), "/", N, "| K=margin21 (conditions presentes):", sum(v["K"] == r["res"][k]["value"] for s, c, r, _ in C for k, v in c["conds"].items() if k in r["res"]), "/", sum(1 for s, c, r, _ in C for k in c["conds"] if k in r["res"]), "| nrelax egal:", sum(v["ok_A21"] for v in allc))
print("R-A22 succ/cert/touch egaux:", sum(v["ok_A22"] for v in allc), "/", N)
sc = lambda k: np.array([c["conds"][k]["succ_cert"] for s, c, _, _ in C]); sm = lambda k: np.array([c["conds"][k]["succ_model"] for s, c, _, _ in C])
print("E1", round(np.mean(sc("margin_0.1") == 1), 3), "E2", round(np.mean(sm("margin_0.25") == 1), 3))
kc = [x for x in C if x[1]["conds"]["margin_0.25"]["K"] <= x[3]]; print("E3 cellules", len(kc), "succ_model=1:", round(np.mean([x[1]["conds"]["margin_0.25"]["succ_model"] == 1 for x in kc]), 3))
a = np.array([(c["conds"]["margin_0.25"]["succ_cert"], c["conds"]["control_0.25"]["succ_cert"]) for s, c, _, _ in C]); print("E4", round(a[:, 0].mean(), 3), round(a[:, 1].mean(), 3), "p", wilcoxon(a[:, 0], a[:, 1], alternative="greater").pvalue)
for q in (0.1, 0.25, 0.5): print(f"q={q}: succ_model marge {sm(f'margin_{q}').mean():.3f} controle {sm(f'control_{q}').mean():.3f} | K marge {np.mean([c['conds'][f'margin_{q}']['K'] for s,c,_,_ in C]):.2f} controle {np.mean([c['conds'][f'control_{q}']['K'] for s,c,_,_ in C]):.2f}")
print("R-M2: compile", sum(v["compiled"] for v in allc), "/", N, "| pair_bad", sum(v.get("pair_bad", 0) for v in allc), "| loop_diff max", max(v["loop_diff"] for v in allc), "| det", sum(v["det"] for v in allc), "| forbidden", sum(v["forbidden"] for v in allc), "| mutants", sum(v.get("mut_total", 0) for v in allc), "detectes", sum(v.get("mut_detected", 0) for v in allc))
print("R-CERT ok:", sum(v["cert_ok"] for v in allc), "/", N, "| closure:", {k: sum(v["closure_status"] == k for v in allc) for k in set(v["closure_status"] for v in allc)}, "| champs:", set(tuple(v["cert_fields"]) for v in allc))
