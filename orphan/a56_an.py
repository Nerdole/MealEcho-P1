"""Addendum 56 : analyse. usage: python -m orphan.a56_an"""
import glob, json, statistics
A54 = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a54_*.json")) for x in json.load(open(f))}
A52 = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a52_*_S1.json")) for x in json.load(open(f))}
A56 = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a56_*.json")) for x in json.load(open(f))}
D = lambda e: 100 * (e["ctl"] - e["gru"]); med = statistics.median
rows = sorted({(k[0], k[1]) for k in A56}); print("lignes (graine, instance):", len(rows), "| calculés q05:", sum(A56[(*r, "q05")]["computed"] for r in rows), "q10:", sum(A56[(*r, "q10")]["computed"] for r in rows), "| thetas par graine:", {S: (A56[(S, [r[1] for r in rows if r[0] == S][0], "q05")]["theta_value"], A56[(S, [r[1] for r in rows if r[0] == S][0], "q10")]["theta_value"]) for S in sorted({r[0] for r in rows})})
def pt(r, th):
    if th in ("t0", "q25"):
        a = A54.get((*r, th)); b = A52.get((*r, th))
        if not a or not isinstance(a["S1x"], dict): return None
        return dict(K=b["K"], covH=b["covH"], dS1=D(a["S1x"]["E1p"]), dEH=D(a["S1x"]["EH"]))
    x = A56[(*r, th)]
    return dict(K=x["K"], covH=x["covH"], dS1=D(x["S1"]), dEH=D(x["EH"])) if x["computed"] else None
TH = ("t0", "q05", "q10", "q25"); elig = [r for r in rows if all(pt(r, t) for t in TH)]; print("lignes éligibles (4 θ calculés):", len(elig), "par graine:", {S: sum(1 for r in elig if r[0] == S) for S in sorted({r[0] for r in rows})})
P = {r: {t: pt(r, t) for t in TH} for r in elig}
mk = sum(all(P[r][TH[i]]["K"] >= P[r][TH[i + 1]]["K"] for i in range(3)) for r in elig); print("P1 K non croissant:", mk, "/", len(elig), "= %.0f%%" % (100 * mk / len(elig)))
md = sum(all(P[r][TH[i]]["dEH"] >= P[r][TH[i + 1]]["dEH"] for i in range(3)) for r in elig); print("P2 Δ_EH non croissant:", md, "/", len(elig), "= %.0f%%" % (100 * md / len(elig)))
def dom(a, b): return a["dEH"] >= b["dEH"] and a["covH"] >= b["covH"] and (a["dEH"] > b["dEH"] or a["covH"] > b["covH"])
cp = {}
for r in elig:
    for t in ("q05", "q10"):
        p = P[r][t]; nd = not any(dom(P[r][u], p) for u in TH if u != t)
        if nd and p["covH"] >= P[r]["t0"]["covH"] + 0.05 and p["dEH"] >= P[r]["q25"]["dEH"] + 5: cp.setdefault(r, []).append(t)
print("P3 lignes avec point de compromis:", len(cp), "/", len(elig), "= %.0f%%" % (100 * len(cp) / len(elig)), "| graines:", sorted({r[0] for r in cp}), "| par graine", {S: sum(1 for r in cp if r[0] == S) for S in sorted({r[0] for r in rows})}, "| par θ", {t: sum(t in v for v in cp.values()) for t in ("q05", "q10")})
for t in ("q05", "q10"):
    c = [r for r in rows if pt(r, t)]; thr = 5 if t == "q05" else 5
    print(f"P4 {t}: |Δ_S1|<5 pour", sum(abs(pt(r, t)["dS1"]) < 5 for r in c), "/", len(c), "= %.0f%%" % (100 * sum(abs(pt(r, t)["dS1"]) < 5 for r in c) / len(c)))
print("P5 couverture c_H(q10)>=c_H(q05)>=c_H(t0):", sum(P[r]["q10"]["covH"] >= P[r]["q05"]["covH"] >= P[r]["t0"]["covH"] for r in elig), "/", len(elig))
for t in TH: print("  médianes", t, "K", med([P[r][t]["K"] for r in elig]), "c_H %.3f" % med([P[r][t]["covH"] for r in elig]), "Δ_S1 %.1f" % med([P[r][t]["dS1"] for r in elig]), "Δ_EH %.1f" % med([P[r][t]["dEH"] for r in elig]))
