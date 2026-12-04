"""Addendum 58 : analyse H1, H4 (+ H2 si a58_mc.json existe). usage: python -m orphan.a58_an"""
import json, statistics, os
R = json.load(open("results_margin/orphan/a58_core.json")); rows = R["rows"]; med = statistics.median; C = [r for r in rows if r["cert0"]]
print("coherence exact(eps=0)==ctl_out:", R["coherence"][0], "/", R["coherence"][1], "| fermeture k=0 == A50:", sum(r["k0_matches_A50"] for r in rows), "/", len(rows), "| certifies:", len(C))
for k in (1, 2):
    lost = [r for r in C if not r[f"cl{k}"]]; print(f"H1 k={k} : perdent la fermeture {len(lost)} / {len(C)} = {100*len(lost)/len(C):.1f}%", end="")
    for t in ("t0", "q25"): ct = [r for r in C if r["theta"] == t]; print(f" | {t}: {sum(not r[f'cl{k}'] for r in ct)}/{len(ct)}", end="")
    print()
print("monotonie k (cl0>=cl1>=cl2) :", sum((not r["cl1"] or r["cl0"]) and (not r["cl2"] or r["cl1"]) for r in rows), "/", len(rows))
for m in ("N1", "N2"):
    for q in (0.01, 0.05, 0.2):
        d = [100 * (r["p0"] - r[f"{m}_{q}"]) for r in C]; print(f"H4 {m} q={q} : baisse mediane {med(d):.1f} pts (Q1 {sorted(d)[len(d)//4]:.1f}, Q3 {sorted(d)[3*len(d)//4]:.1f}) ; p0 median {100*med([r['p0'] for r in C]):.1f}% -> {100*med([r[f'{m}_{q}'] for r in C]):.1f}%")
    for t in ("t0", "q25"): d = [100 * (r["p0"] - r[f"{m}_0.05"]) for r in C if r["theta"] == t]; print(f"   {m} 0.05 {t} : baisse mediane {med(d):.1f} pts (n={len(d)})")
if os.path.exists("results_margin/orphan/a58_mc.json"):
    M = json.load(open("results_margin/orphan/a58_mc.json")); print("H2 cellules", len(M), "accord", sum(x["ok"] for x in M), "/", len(M), f"= {100*sum(x['ok'] for x in M)/len(M):.1f}%", "| desaccords:", [(x["m"], x["q"], round(x["exact"], 4), round(x["mc"], 4)) for x in M if not x["ok"]][:5])
print("H3 : NON EVALUABLE (poids GRU absents)")
