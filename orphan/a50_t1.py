"""Addendum 50 T1/T4/T6. usage: python -m orphan.a50_t1"""
import glob, json, random, os
from .backends.registry import get_env
from .analysis.function import evaluate_controller
from .verify.verifier import _readjson
from .verify.heavy import build_controller
from .scope import status_of, to_t
OUT = "results_margin/orphan/a50_t1.json"
def load(d): return json.load(open(d + "/certificate.json")), json.load(open(d + "/controller.json"))
if __name__ == "__main__":
    res = dict(T1=[], T4=[], T6=[])
    for d in sorted(glob.glob("results_margin/orphan/scoped/S0/*")):
        cert, cd = load(d); env = get_env(cert["env"]); fn = evaluate_controller(build_controller(cd), env).value
        roll = "CERTIFIED_REACHABLE_COMPLETE" if fn["touch"] == 0 else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN"; st, _ = status_of(cd, env, env.starts); sc = cert["scope"]
        res["T1"].append(dict(name=cert["name"], backend=cert["env"]["backend"], roll=roll, exh=st["closure_status_D"], claimed=cert["claims"]["closure_status"], agree=roll == st["closure_status_D"], touch=fn["touch"], n_und=st["n_undeclared_reached"], unk=st["unknown_obs_reached"]))
        # T4 : monotonie sur 20 sous-ensembles aleatoires de D
        rng = random.Random(f"t4-{cert['name']}"); S = [to_t(x) for x in sc["domain"]["starts"]]; viol = 0
        for j in range(20):
            sub = rng.sample(S, rng.randint(1, len(S))); s2, _ = status_of(cd, env, sub)
            if sc["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE" and s2["closure_status_D"] != "CERTIFIED_REACHABLE_COMPLETE": viol += 1
        res["T4"].append(dict(name=cert["name"], level="S0", viol=viol))
    for lv in ("S1", "S2"):
        for d in sorted(glob.glob(f"results_margin/orphan/scoped/{lv}/*")):
            cert, cd = load(d); env = get_env(cert["env"]); sc = cert["scope"]; S = [to_t(x) for x in sc["domain"]["starts"]]; rng = random.Random(f"t4-{lv}-{cert['name']}"); viol = 0
            for j in range(20):
                sub = rng.sample(S, rng.randint(1, len(S))); s2, _ = status_of(cd, env, sub)
                if sc["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE" and s2["closure_status_D"] != "CERTIFIED_REACHABLE_COMPLETE": viol += 1
            res["T4"].append(dict(name=cert["name"], level=lv, viol=viol))
    for d in sorted(glob.glob("results_margin/orphan/scoped/S0/*")):
        cert, cd = load(d)
        if cert["env"]["backend"] != "relay6": continue
        r = dict(name=cert["name"], S0=cert["scope"]["closure_status_D"])
        for lv in ("S1", "S2"): r[lv] = json.load(open(d.replace("/S0/", f"/{lv}/") + "/certificate.json"))["scope"]["closure_status_D"]; r["n_und_" + lv] = json.load(open(d.replace("/S0/", f"/{lv}/") + "/certificate.json"))["scope"]["n_undeclared_reached"]
        res["T6"].append(r)
    json.dump(res, open(OUT, "w"), indent=1)
    T1 = res["T1"]; print("T1 accords:", sum(x["agree"] for x in T1), "/", len(T1), "| par backend:", {b: (sum(x["agree"] for x in T1 if x["backend"] == b), sum(x["backend"] == b for x in T1)) for b in ("relay6", "seqmem2", "taxi")})
    print("T1 divergences:", [(x["name"], x["roll"][:8], x["exh"][:8]) for x in T1 if not x["agree"]][:10])
    print("T1 statut revendique != exhaustif:", sum(x["claimed"] != x["exh"] for x in T1))
    print("T4 violations:", sum(x["viol"] for x in res["T4"]), "sur", len(res["T4"]), "paquets-niveaux x 20 sous-ensembles")
