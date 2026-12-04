"""Addendum 54 : analyse. usage: python -m orphan.a54_an"""
import glob, json, statistics
from scipy.stats import spearmanr
R = [x for f in sorted(glob.glob("results_margin/orphan/a54_*.json")) for x in json.load(open(f))]; print("paquets:", len(R))
a52 = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a52_*_S1.json")) for x in json.load(open(f))}
S1c = [r for r in R if isinstance(r["S1x"], dict)]; print("S1x calculés:", len(S1c), "| non calculés (A52):", sum(r["S1x"] is None for r in R), "| timeout cette fois:", sum(r["S1x"] == "timeout" for r in R), "| reproduction M identique à A52:", sum(r.get("repro_M") is True for r in S1c), "/", len(S1c))
D = lambda e: 100 * (e["ctl"] - e["gru"])
def med(x): return statistics.median(x)
# P1
ag = [(r["S0x"]["E0"]["agree"] * r["S0x"]["E0"]["n"], r["S0x"]["E0"]["n"]) for r in R]; print("P1 accord par départ E0: %.1f%% (%d/%d) | Δ=0: %d/%d paquets" % (100 * sum(a for a, _ in ag) / sum(n for _, n in ag), sum(a for a, _ in ag), sum(n for _, n in ag), sum(D(r["S0x"]["E0"]) == 0 for r in R), len(R)))
def deg(rs, get): return sum(D(get(r)) <= -5 for r in rs), len(rs)
for lab, th in (("tous", None), ("t0", "t0"), ("q25", "q25")):
    rr = [r for r in R if th is None or r["theta"] == th]
    print(f"[{lab}] S0x E1 dégradés {deg(rr, lambda r: r['S0x']['E1'])}, Δ médian {med([D(r['S0x']['E1']) for r in rr]):.1f} | S0x EH dégradés {deg(rr, lambda r: r['S0x']['EH'])}, Δ médian {med([D(r['S0x']['EH']) for r in rr]):.1f}")
for lab, th in (("tous", None), ("t0", "t0"), ("q25", "q25")):
    rr = [r for r in S1c if th is None or r["theta"] == th]
    print(f"[{lab}] S1x S1: |Δ|<5 {sum(abs(D(r['S1x']['E1p'])) < 5 for r in rr)}/{len(rr)}, Δ médian {med([D(r['S1x']['E1p']) for r in rr]):.1f} | S1x EH dégradés {deg(rr, lambda r: r['S1x']['EH'])}, Δ médian {med([D(r['S1x']['EH']) for r in rr]):.1f}")
pair = [D(r["S1x"]["EH"]) - D(r["S0x"]["EH"]) for r in S1c]; print("P5 Δ_EH(S1x) - Δ_EH(S0x) apparié: médiane %.1f pts" % med(pair), "| S0x EH médian (mêmes paquets) %.1f, S1x EH médian %.1f" % (med([D(r["S0x"]["EH"]) for r in S1c]), med([D(r["S1x"]["EH"]) for r in S1c])))
rho = spearmanr([a52[(r["S"], r["inst"], r["theta"])]["covH"] for r in S1c], [D(r["S1x"]["EH"]) for r in S1c]); print("P6 Spearman covH vs Δ_EH (S1x):", round(rho.statistic, 3), "n=", len(S1c))
for lab, k, get in (("S0x EH", "S0x", lambda r: r["S0x"]["EH"]), ("S1x EH", "S1x", lambda r: r["S1x"]["EH"])):
    rr = R if k == "S0x" else S1c; n = sum(get(r)["n"] for r in rr); print("P7", lab, "contrôleur réussit/GRU échoue: %.1f%% des départs ; GRU réussit/contrôleur échoue: %.1f%%" % (100 * sum(get(r)["c_only"] for r in rr) / n, 100 * sum(get(r)["g_only"] for r in rr) / n), "| GRU succès médian %.2f, contrôleur %.2f" % (med([get(r)["gru"] for r in rr]), med([get(r)["ctl"] for r in rr])))
