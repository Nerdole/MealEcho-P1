"""Addendum 52 : analyse. usage: python -m orphan.a52_an"""
import glob, json, statistics
def load(DE): return {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob(f"results_margin/orphan/a52_*_{DE}.json")) for x in json.load(open(f))}
a, b = load("S0"), load("S1"); keys = sorted(a)
print("paquets:", len(a), "| S1 présents:", len(b))
print("P1 reproduction:", sum(a[k].get("repro") is True for k in keys), "/", len(keys))
nc = [k for k in keys if not b.get(k, {}).get("computed")]; C = [k for k in keys if b.get(k, {}).get("computed")]
print("S1 calculés:", len(C), "non calculés (>120 s):", len(nc))
print("P2 S1 ⊆ M(S1):", sum(b[k]["S1_in_M"] for k in C), "/", len(C), " (en %% %.1f)" % (100 * sum(b[k]["S1_in_M"] for k in C) / max(1, len(C))))
d = [100 * (b[k]["covH"] - a[k]["covH"]) for k in C]
print("c0 médiane %.3f ; c1 médiane %.3f ; delta pts: médiane %.1f, quartiles %s" % (statistics.median(a[k]["covH"] for k in C), statistics.median(b[k]["covH"] for k in C), statistics.median(d), [round(x, 1) for x in statistics.quantiles(d, n=4)]))
print("P3 delta >= 10 pts:", sum(x >= 10 for x in d), "/", len(d), "=%.0f%%" % (100 * sum(x >= 10 for x in d) / len(d)), "| delta < 5 pts (médiane):", statistics.median(d) < 5, "| delta<0:", sum(x < 0 for x in d))
print("P4 médiane c1 %.3f (attendu 0.30-0.80)" % statistics.median(b[k]["covH"] for k in C))
def share(r): t = sum(r["cause_H"].values()); return r["cause_H"]["unk"] / t if t else None
sh = [(share(a[k]), share(b[k])) for k in C if share(a[k]) is not None and share(b[k]) is not None]; dd = [100 * (x - y) for x, y in sh]
print("P5 part 'obs inconnue' parmi exclus de H: S0 médiane %.3f, S1 médiane %.3f ; baisse (pts) médiane %.1f ; paquets comparables %d/%d" % (statistics.median(x for x, _ in sh), statistics.median(y for _, y in sh), statistics.median(dd), len(sh), len(C)))
g = [b[k]["gru_succ_S1"] for k in C]; print("P6 GRU succès S1 >= 90%%: %d/%d paquets ; médiane %.3f" % (sum(x >= 0.9 for x in g), len(g), statistics.median(g)))
print("K médiane S0 %s -> S1 %s ; |det| médiane %s -> %s" % (statistics.median(a[k]["K"] for k in C), statistics.median(b[k]["K"] for k in C), statistics.median(a[k]["ndet"] for k in C), statistics.median(b[k]["ndet"] for k in C)))
