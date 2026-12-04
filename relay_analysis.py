import json, glob, numpy as np, collections
from scipy.stats import spearmanr, wilcoxon
from relay import make_instance
J = list(range(101, 125)); KH = {}
for j in J:
    r = json.load(open(f"results_margin/relay/kh_{j}.json")); KH[j] = {int(h): int(v) for h, v in r["KH"].items()}
grid = [1, 2, 3, 4, 5, 6]; K95 = {}; PG = {}
for cond in ("full", "mid", "min"):
    seeds = [json.load(open(f)) for f in sorted(glob.glob(f"results_margin/relay/ref_{cond}_?.json"))]; keep = [r for r in seeds if r["crit"] >= 0.85]
    print(cond, "seeds kept", len(keep), "/", len(seeds), "(CRIT", [round(r["crit"], 3) for r in seeds], ")")
    if len(keep) < 2: print("  condition NOT admitted"); continue
    k = {}
    for j in J:
        vals = []
        for r in keep:
            pg = r["gru"][str(j)]; pk = r["PK"][str(j)]; vals.append(next((K for K in grid if pk[str(K)] >= pg - 0.05), 8))
        k[j] = float(np.median(vals))
    K95[cond] = k
rows = {j: make_instance(j) for j in J}
for cond, k in K95.items():
    a = np.array([KH[j][30] for j in J]); b = np.array([k[j] for j in J]); d = b - a
    print(f"\n[{cond}] K_95 dist {dict(collections.Counter(b.tolist()))}  K_H(30) dist {dict(collections.Counter(a.tolist()))}")
    print(f"  P1 K95>=KH30: {np.mean(d >= 0):.2f}   equality K95==KH30: {np.mean(d == 0):.2f}   mean gap {d.mean():.2f}   censored(8): {int((b == 8).sum())}")
    for name, x in (("K_H(30)", a), ("K_H(14)", np.array([KH[j][14] for j in J])), ("K_H(10)", np.array([KH[j][10] for j in J])), ("S", np.array([sum(KH[j].values()) for j in J])),
                    ("Q", np.array([rows[j].Q for j in J])), ("m*", np.array([rows[j].m_star for j in J])), ("C", np.array([rows[j].C for j in J]))):
        rho = spearmanr(x, b) if len(set(x)) > 1 and len(set(b)) > 1 else None
        print(f"  rho({name},K95) = {'n/a (constant)' if rho is None else f'{rho.statistic:.2f} p={rho.pvalue:.3f}'}")
if len(K95) == 3:
    G = {c: np.mean([K95[c][j] - KH[j][30] for j in J]) for c in K95}; print("\nP3 gaps", {c: round(float(v), 2) for c, v in G.items()}, "order G_min<G_mid<G_full:", G["min"] < G["mid"] < G["full"])
    d = [K95["min"][j] - K95["full"][j] for j in J]
    try: print("Wilcoxon min vs full:", wilcoxon(d))
    except Exception as e: print("wilcoxon failed", e)
