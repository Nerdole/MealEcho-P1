"""Addendum 51 : domaine maximal certifie M. usage: python -m orphan.a51_m"""
import glob, json, random, statistics
from .backends.relay6_env import relay6_env
from .scope import reach, to_t
OUT = "results_margin/orphan/a51_m.json"
def one(d):
    cert = json.load(open(d + "/certificate.json")); cd = json.load(open(d + "/controller.json")); env, m = relay6_env(cert["env"]["seed"]); det = {tuple(x) for x in cd["determined"]}
    U = [s for s in m.states if s[4] == 0]; S1 = [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]; M = set(); cause = dict(unk=0, und=0, both=0)
    for x in U:
        cells, unk = reach(cd, env, [x]); und = bool(cells - det)
        if not unk and not und: M.add(x)
        elif unk and not und: cause["unk"] += 1
        elif und and not unk: cause["und"] += 1
        else: cause["both"] += 1
    S0 = [tuple(x) for x in env.starts]; rng = random.Random("a51-" + cert["name"]); Ml = sorted(M); agree = 0; N = 200
    for j in range(N):
        if j < 100 or not Ml: sub = rng.sample(U, rng.randint(1, len(U)))
        else:
            sub = rng.sample(Ml, rng.randint(1, len(Ml)))
            if j % 2 == 0 and len(M) < len(U): sub = sub + [rng.choice([u for u in U if u not in M])]
        cells, unk = reach(cd, env, sub); cert_ = not unk and not (cells - det); agree += cert_ == (set(sub) <= M)
    K = cd["n_states"]; O = len(cd["obs"]); name = cert["name"]
    return dict(name=name, S=name.split("_")[0], inst=name.split("_")[1], theta=name.split("_")[2], K=K, O=O, ndet=len(det), cov_det=len(det) / (K * O), nU=len(U), nM=len(M), cov=len(M) / len(U), cov_S1=len(M & set(S1)) / len(S1), S0_in_M=all(x in M for x in S0), S0_cert=cert["scope"]["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE", cause=cause, P2=[agree, N], M=[list(x) for x in Ml])
if __name__ == "__main__":
    res = [one(d) for d in sorted(glob.glob("results_margin/orphan/scoped/S0/b*"))]; json.dump(res, open(OUT, "w"))
    from scipy.stats import spearmanr
    c = [r for r in res if r["S0_cert"]]
    print("n", len(res), "certifies S0", len(c))
    print("P1 S0⊆M == certifie S0 :", sum(r["S0_in_M"] == r["S0_cert"] for r in res), "/", len(res), "| certifies avec S0⊆M:", sum(r["S0_in_M"] for r in c), "/", len(c), "| non certifies avec S0⊆M:", sum(r["S0_in_M"] for r in res if not r["S0_cert"]))
    print("P2 :", sum(r["P2"][0] for r in res), "/", sum(r["P2"][1] for r in res), "divergences par paquet:", [(r["name"], r["P2"]) for r in res if r["P2"][0] != r["P2"][1]][:5])
    cv = [r["cov"] for r in c]; print("P3 couverture |M|/|U| (certifies S0): médiane %.3f min %.3f max %.3f ; quartiles" % (statistics.median(cv), min(cv), max(cv)), [round(x, 3) for x in statistics.quantiles(cv, n=4)])
    print("   S1 couverts |M∩S1|/|S1| médiane %.3f ; tous paquets: médiane cov %.3f" % (statistics.median([r["cov_S1"] for r in c]), statistics.median([r["cov"] for r in res])))
    ex = {k: sum(r["cause"][k] for r in res) for k in ("unk", "und", "both")}; T = sum(ex.values()); print("P4 causes (départs exclus):", ex, {k: round(v / T, 3) for k, v in ex.items()})
    rho = spearmanr([r["cov"] for r in c], [r["cov_det"] for r in c]); print("P5 Spearman |M|/|U| vs det/(K*O) :", round(rho.statistic, 3), "p=%.3g" % rho.pvalue)
    by = {(r["S"], r["inst"], r["theta"]): r for r in res}; pairs = [(by[(s, i, "t0")], by[(s, i, "q25")]) for (s, i, t) in by if t == "t0" and (s, i, "q25") in by]
    inc = sum(set(map(tuple, a["M"])) >= set(map(tuple, b["M"])) for a, b in pairs); big = sum(a["nM"] >= b["nM"] for a, b in pairs); strict = sum(a["nM"] > b["nM"] for a, b in pairs); less = sum(a["nM"] < b["nM"] for a, b in pairs)
    print("P6 paires:", len(pairs), "| M(t0)⊇M(q25):", inc, "| |M(t0)|>=|M(q25)|:", big, "(>:", strict, "<:", less, ")")
