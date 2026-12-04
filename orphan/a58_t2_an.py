"""Addendum 58 etape 2 : analyse de la batterie. usage: python -m orphan.a58_t2_an"""
import json, collections
R = json.load(open("results_margin/orphan/a58_t2.json")); C = ["D0", "D0b"] + [f"D{i}" for i in range(1, 14)]; F = C[2:]
print("executions:", len(R), "| bundles:", len({r["name"] for r in R}))
print("classe | applicables | detectes(complet) | detectes(gele seul) | portee_verifiee affichee")
tot = collections.Counter()
# D10 est applicable : le test "changed" du harnais ignore protocol_id (defaut du harnais, declare post hoc)
for c in C:
    x = [r for r in R if r["cls"] == c]; app = [r for r in x if r["changed"] or c in ("D0", "D0b", "D10")]; na = len(x) - len(app)
    det = sum(r["full"] == "FAIL" for r in app); fr = sum(r["frozen"] == "FAIL" for r in app); pv = sum(r["portee_verifiee"] for r in app)
    print(f"{c:4} | {len(app):3} (NA {na}) | {det:3} | {fr:3} | {pv:3}")
    if c in F: tot["app"] += len(app); tot["det"] += det; tot["pv"] += pv
    if c in F[:-1]: tot["fr"] += fr; tot["app12"] += len(app)
ctrl = [r for r in R if r["cls"] in ("D0", "D0b")]
print("P1 : detection D1-D13 :", tot["det"], "/", tot["app"], "| non detectes:", [(r["cls"], r["name"]) for r in R if r["cls"] in F and (r["changed"] or r["cls"] == "D10") and r["full"] != "FAIL"][:5])
print("P2 : gele seul sur D1-D12 :", tot["fr"], "/", tot["app12"], "| D13 gele seul :", sum(r["frozen"] == "FAIL" for r in R if r["cls"] == "D13"), "/", sum(r["cls"] == "D13" for r in R))
print("P3 : faux positifs controles :", sum(r["full"] == "FAIL" for r in ctrl), "/", len(ctrl))
print("P4 : controles avec portee etablie + libelle perturbation NON nominale :", sum(r["est"] and r["dist_label"] for r in ctrl), "/", len(ctrl), "| sorties falsifiees affichant 'Portee verifiee' :", tot["pv"])
