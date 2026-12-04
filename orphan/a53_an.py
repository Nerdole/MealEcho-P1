"""Addendum 53 : analyse. usage: python -m orphan.a53_an"""
import glob, json, statistics
A = {(x["S"], x["inst"], x["conf"]): x for f in sorted(glob.glob("results_margin/orphan/a53_*.json")) for x in json.load(open(f))}
def a52(DE): return {(x["S"], x["inst"]): x for f in sorted(glob.glob(f"results_margin/orphan/a52_*_{DE}.json")) for x in json.load(open(f)) if x["theta"] == "q25"}
s0, s1 = a52("S0"), a52("S1"); P = sorted({(k[0], k[1]) for k in A}); print("paquets q25:", len(P), "| non calculés par config:", {c: sum(not A[(s, i, c)].get("computed") for s, i in P) for c in ("f0", "f25", "f50", "f100", "C")})
ok = [p for p in P if all(A[(*p, c)].get("computed") for c in ("f0", "f25", "f50", "f100", "C"))]; print("calculés pour les 5 configs:", len(ok))
r0 = sum(A[(*p, "f0")]["M"] == s0[p]["M"] for p in P if A[(*p, "f0")].get("computed")); r1 = sum(A[(*p, "f100")]["M"] == s1[p]["M"] for p in P if A[(*p, "f100")].get("computed"))
print("P1 reproduction: f0 == A52 S0:", r0, "/", len(P), "| f100 == A52 S1:", r1, "/", len(P))
c = lambda p, k: A[(*p, k)]["c_H"]
mono = [c(p, "f0") <= c(p, "f25") <= c(p, "f50") <= c(p, "f100") for p in ok]; print("P2 monotonie:", sum(mono), "/", len(mono), "= %.0f%%" % (100 * sum(mono) / len(mono)))
for k in ("f0", "f25", "f50", "f100"): print("   c_H médiane", k, round(statistics.median(c(p, k) for p in ok), 3), "| K médian", statistics.median(A[(*p, k)]["K"] for p in ok), "| ndet médian", statistics.median(A[(*p, k)]["ndet"] for p in ok))
g50 = statistics.median(c(p, "f50") - c(p, "f0") for p in ok); g100 = statistics.median(c(p, "f100") - c(p, "f0") for p in ok); print("P3 médiane(c50-c0) = %.3f ; médiane(c100-c0) = %.3f ; rapport %.2f (seuil 0.25 ; réfutation < 0.10)" % (g50, g100, g50 / g100 if g100 else float("nan")))
gC = [A[(*p, "C")]["c_HC"] - A[(*p, "f0")]["c_HC"] for p in ok]; gS = [A[(*p, "f100")]["c_HC"] - A[(*p, "f0")]["c_HC"] for p in ok]; dif = [s - cc for s, cc in zip(gS, gC)]
print("P4 gain contrôle (médiane) %.3f ; gain S1 (médiane) %.3f ; différence médiane S1-C: %.3f (seuil 0.05) ; contrôle >= 80%% de S1 (médianes): %s" % (statistics.median(gC), statistics.median(gS), statistics.median(dif), statistics.median(gC) >= 0.8 * statistics.median(gS)))
# P5 : donnees A52 (117 calcules)
s0a = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a52_*_S0.json")) for x in json.load(open(f))}; s1a = {(x["S"], x["inst"], x["theta"]): x for f in sorted(glob.glob("results_margin/orphan/a52_*_S1.json")) for x in json.load(open(f))}
C = [k for k in s0a if s1a[k].get("computed")]; same = [k for k in C if s1a[k]["K"] == s0a[k]["K"]]; gain = [100 * (s1a[k]["covH"] - s0a[k]["covH"]) for k in same]
print("P5 (A52, 117 calculés) K identique:", len(same), "| gain >= 10 pts:", sum(g >= 10 for g in gain), "/", len(gain), "= %.0f%%" % (100 * sum(g >= 10 for g in gain) / max(1, len(gain))), "| gain médian %.1f pts" % (statistics.median(gain) if gain else float("nan")))
