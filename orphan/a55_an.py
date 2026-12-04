"""Addendum 55 : analyse Q1-Q5. usage: python -m orphan.a55_an"""
import glob, json, statistics, numpy as np
from scipy.stats import spearmanr
C = {(r["pop"], r["name"]): r for r in json.load(open("results_margin/orphan/a55_cost.json"))}
A54 = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a54_*.json")) for x in json.load(open(f))}
A52 = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a52_*_S1.json")) for x in json.load(open(f))}
nm = lambda k: f"b{k[0]}_{k[1]}_{k[2]}"; D = lambda e: 100 * (e["ctl"] - e["gru"]); med = statistics.median
S1 = [k for k, r in A54.items() if isinstance(r["S1x"], dict)]; print("S1x:", len(S1), "| coût trouvé:", sum(("S1x", nm(k)) in C for k in S1))
# Q1
fid = [D(A54[k]["S1x"]["E1p"]) for k in S1]; fl = [C[("S1x", nm(k))]["flash"] for k in S1]; cy = [C[("S1x", nm(k))]["wcet_w0"] for k in S1]
r = spearmanr(fid, fl); r2 = spearmanr(fid, cy); print("Q1 Spearman fidélité(Δ S1) vs flash: %.3f ; vs borne W0: %.3f (n=%d)" % (r.statistic, r2.statistic, len(S1)))
pairs = [(S, i) for (S, i, t) in A54 if t == "t0" and (S, i, "q25") in A54 and ("S1x", f"b{S}_{i}_t0") in C and ("S1x", f"b{S}_{i}_q25") in C]
ge = sum(C[("S1x", f"b{S}_{i}_t0")]["flash"] >= C[("S1x", f"b{S}_{i}_q25")]["flash"] for S, i in pairs); gt = sum(C[("S1x", f"b{S}_{i}_t0")]["flash"] > C[("S1x", f"b{S}_{i}_q25")]["flash"] for S, i in pairs)
print("   paires t0/q25 (S1x) flash(t0)>=flash(q25): %d/%d (strictement >: %d) ; flash médian t0 %s q25 %s ; K médian t0 %s q25 %s" % (ge, len(pairs), gt, med([C[("S1x", f"b{S}_{i}_t0")]["flash"] for S, i in pairs]), med([C[("S1x", f"b{S}_{i}_q25")]["flash"] for S, i in pairs]), med([C[("S1x", f"b{S}_{i}_t0")]["K"] for S, i in pairs]), med([C[("S1x", f"b{S}_{i}_q25")]["K"] for S, i in pairs])))
P0 = [(S, i) for (S, i, t) in A54 if t == "t0" and (S, i, "q25") in A54]; ge0 = sum(C[("S0x", f"b{S}_{i}_t0")]["flash"] >= C[("S0x", f"b{S}_{i}_q25")]["flash"] for S, i in P0); print("   paires t0/q25 (S0x, 67 paires) flash(t0)>=flash(q25): %d/%d" % (ge0, len(P0)))
# Q2
pa = [k for k in S1 if ("S0x", nm(k)) in C]; fr = [100 * (C[("S1x", nm(k))]["flash"] / C[("S0x", nm(k))]["flash"] - 1) for k in pa]; cr = [100 * (C[("S1x", nm(k))]["wcet_w0"] / C[("S0x", nm(k))]["wcet_w0"] - 1) for k in pa]; c5 = [100 * (C[("S1x", nm(k))]["wcet_w5"] / C[("S0x", nm(k))]["wcet_w5"] - 1) for k in pa]
print("Q2 variation S0x->S1x (n=%d) : flash médiane %+.1f %% [Q1 %+.1f, Q3 %+.1f] ; borne W0 médiane %+.1f %% [%+.1f, %+.1f] ; W5 médiane %+.1f %%" % (len(pa), med(fr), *np.percentile(fr, [25, 75]), med(cr), *np.percentile(cr, [25, 75]), med(c5)))
print("   valeurs absolues : flash S0x %s -> S1x %s ; W0 S0x %s -> S1x %s ; K %s -> %s ; O %s -> %s" % (med([C[('S0x', nm(k))]['flash'] for k in pa]), med([C[('S1x', nm(k))]['flash'] for k in pa]), med([C[('S0x', nm(k))]['wcet_w0'] for k in pa]), med([C[('S1x', nm(k))]['wcet_w0'] for k in pa]), med([C[('S0x', nm(k))]['K'] for k in pa]), med([C[('S1x', nm(k))]['K'] for k in pa]), med([C[('S0x', nm(k))]['O'] for k in pa]), med([C[('S1x', nm(k))]['O'] for k in pa])))
# Q3
W = {s: sum(np.load(f"results_margin/rl18/gru_{s}.npz")[k].size for k in np.load(f"results_margin/rl18/gru_{s}.npz").files) * 4 for s in (0, 1, 3, 4)}; print("   GRU float32 poids seuls (octets):", W)
ref = {"float32": lambda s: W[s], "int8": lambda s: W[s] / 4, "int4": lambda s: W[s] / 8}
zone = {k: (D(A54[k]["S1x"]["E1p"]) >= -5 and D(A54[k]["S1x"]["EH"]) >= -10 and A52[k]["covH"] >= 0.5) for k in S1}; print("Q3 contrôleurs satisfaisant fidélité+couverture (avant ressources): %d/%d ; t0: %d/%d, q25: %d/%d" % (sum(zone.values()), len(S1), sum(v for k, v in zone.items() if k[2] == "t0"), sum(k[2] == "t0" for k in S1), sum(v for k, v in zone.items() if k[2] == "q25"), sum(k[2] == "q25" for k in S1)))
for rn, f in ref.items():
    inz = [k for k in S1 if zone[k] and C[("S1x", nm(k))]["flash"] <= f(k[0])]; seeds = sorted({k[0] for k in inz}); print("   zone complète vs minorant %-7s : %d/%d (%.0f%%) ; graines: %s ; par graine %s" % (rn, len(inz), len(S1), 100 * len(inz) / len(S1), seeds, {s: sum(1 for k in inz if k[0] == s) for s in seeds}))
print("   flash médian zone: %s ; borne W0 médiane: %s ; MACs GRU/pas: %d" % (med([C[('S1x', nm(k))]['flash'] for k in S1 if zone[k]] or [float('nan')]), med([C[('S1x', nm(k))]['wcet_w0'] for k in S1 if zone[k]] or [float('nan')]), 2389 - 53))
# Q5
Q = [r for (p, _), r in C.items() if p == "seqmem2"]; print("Q5 seqmem2 n=%d : flash<=2NO+48: %d (%.1f%%) ; rodata==2NO: %d ; flash min/med/max %d/%d/%d ; W0 min/med/max %d/%d/%d" % (len(Q), sum(r["flash"] <= r["pred"] for r in Q), 100 * sum(r["flash"] <= r["pred"] for r in Q) / len(Q), sum(r["rodata"] == 2 * r["K"] * r["O"] for r in Q), min(r["flash"] for r in Q), med([r["flash"] for r in Q]), max(r["flash"] for r in Q), min(r["wcet_w0"] for r in Q), med([r["wcet_w0"] for r in Q]), max(r["wcet_w0"] for r in Q)))
for p in ("S0x", "S1x"): R = [r for (q, _), r in C.items() if q == p]; print(p, "n=%d flash min/med/max %d/%d/%d ; W0 %d/%d/%d ; W5 %d/%d/%d ; RAM max %d ; flash<=pred %.1f%%" % (len(R), min(r["flash"] for r in R), med([r["flash"] for r in R]), max(r["flash"] for r in R), min(r["wcet_w0"] for r in R), med([r["wcet_w0"] for r in R]), max(r["wcet_w0"] for r in R), min(r["wcet_w5"] for r in R), med([r["wcet_w5"] for r in R]), max(r["wcet_w5"] for r in R), max(r["ram"] for r in R), 100 * sum(r["flash"] <= r["pred"] for r in R) / len(R)))
