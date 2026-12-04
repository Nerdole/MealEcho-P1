"""Pre-registered analysis for experiment C (prereg_next_domain.md Addendum 2)."""
import json, glob, collections, numpy as np
from scipy import stats
KH = {}
for f in glob.glob("results_margin/graphx/kh_*.json"):
    r = json.load(open(f)); KH[(r["family"], r["j"])] = r
GATE = {}; k95 = collections.defaultdict(list); G = collections.defaultdict(list); PK = collections.defaultdict(lambda: collections.defaultdict(list))
for f in glob.glob("results_margin/graphx/gru2_*.json"):
    r = json.load(open(f)); GATE[(r["family"], r["gru_seed"])] = r["crit_gru"]
    if r["crit_gru"] < 0.85: continue
    for j, pg in r["gru"].items():
        v = next((K for K in (1, 2, 4, 8, 16) if r["K"][str(K)][j] >= pg - 0.05), 32); k95[(r["family"], int(j))].append(v); G[r["family"]].append(pg)
        for K in (1, 2, 4, 8, 16): PK[r["family"]][K].append(r["K"][str(K)][j])
print("GATE (CRIT success) per (family,seed):", {k: round(v, 3) for k, v in sorted(GATE.items())}); print("GRU mean success (kept):", {f: round(float(np.mean(v)), 3) for f, v in G.items()}); print("mean P(K):", {f: {K: round(float(np.mean(PK[f][K])), 3) for K in (1, 2, 4, 8, 16)} for f in PK})
def kh(k, H):
    v = KH.get(k, {}).get("KH", {}).get(str(H))
    if v is None: return "missing"
    return 7 if v == "inf" else (int(v) if str(v).isdigit() else "missing")
H4 = (10, 14, 20, 30)
keys = sorted(k for k in k95 if k in KH and all(kh(k, H) != "missing" for H in H4)); miss = sorted(k for k in k95 if k not in keys)
print("instances with complete primary K_H:", len(keys), "| missing/incomplete:", miss)
y = [float(np.median(k95[k])) for k in keys]; S = [sum(kh(k, H) for H in H4) for k in keys]
varies = np.mean([len(set(kh(k, H) for H in H4)) > 1 for k in keys]); print("fraction of instances where K_H differs across horizons:", round(float(varies), 2), "(pertinence condition >= 0.25)")
def corr(x, yy, label):
    if len(set(x)) < 2 or len(set(yy)) < 2: print(f"  {label}: constant input (n={len(x)})"); return None
    r = stats.spearmanr(x, yy); print(f"  {label}: n={len(x)} rho={r[0]:.3f} p={r[1]:.4f}"); return r[0]
print("PRIMARY profile S = sum K_H(10,14,20,30):"); rp = corr(S, y, "S")
print("SECONDARY:"); rs = {H: corr([kh(k, H) for k in keys], y, f"K_H({H})") for H in H4}
corr([KH[k]["Q"] for k in keys], y, "Q"); corr([KH[k]["mstar"] for k in keys], y, "m*")
print("BY FAMILY:")
for f in ("port", "color"):
    ks = [k for k in keys if k[0] == f]
    if len(ks) >= 4: corr([sum(kh(k, H) for H in H4) for k in ks], [float(np.median(k95[k])) for k in ks], f"{f} S")
print("K95 distribution per family:", {f: sorted(collections.Counter(int(np.median(k95[k])) for k in k95 if k[0] == f).items()) for f in ("port", "color")})
best = max([v for v in rs.values() if v is not None], default=None); print("CRITERION: rho(S)>=0.4 & p<0.05 & rho(S)>=max single-H:", rp, "vs best single", best)
