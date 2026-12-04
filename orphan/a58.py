"""Addendum 58 : perturbations N1 (glissement), N2 (perte d'observation), N3 (pire cas <=k glissements). Module HORS du gel.
usage: python -m orphan.a58 core   -> results_margin/orphan/a58_core.json (H1, H4, controle de coherence)
       python -m orphan.a58 mc     -> results_margin/orphan/a58_mc.json (H2)"""
import sys, json, glob, random, math, zlib
from .backends.registry import get_env
from .scope import to_t
OUT = "results_margin/orphan"
def load(d):
    cert = json.load(open(d + "/certificate.json")); cd = json.load(open(d + "/controller.json")); env = get_env(cert["env"]); return cert, cd, env, [to_t(x) for x in cert["scope"]["domain"]["starts"]]
def prep(cd): return {tuple(o): i for i, o in enumerate(cd["obs"])}
def step_nom(cd, oid, st, o):
    if o not in oid: return 0, st
    oi = oid[o]; return cd["cmd"][st][oi], cd["nxt"][st][oi]
def reach_k(cd, env, D, k):
    """Fermeture N3 : (cellules atteintes, obs inconnue) avec au plus k glissements adverses."""
    oid = prep(cd); cells = set(); unk = False; seen = set(); stack = [(to_t(x), cd["initial_state"], 0) for x in D]
    while stack:
        x, st, j = stack.pop()
        if (x, st, j) in seen: continue
        seen.add((x, st, j)); o = env.out(x)
        if env.is_bad(o) or env.is_goal(o): continue
        if o not in oid: unk = True; c, ns = 0, st
        else: cells.add((st, oid[o])); c, ns = step_nom(cd, oid, st, o)
        stack.append((env.delta(x, c), ns, j))
        if j < k: stack.append((env.delta(x, 0), ns, j + 1))
    return cells, unk
def closure_k(cd, env, D, k):
    cells, unk = reach_k(cd, env, D, k); det = {tuple(x) for x in cd["determined"]}
    return (not (cells - det)) and not unk
def p80(cd, env, starts, model, q, HOR=80):
    """Probabilite exacte de succes (convention A54). model: 'N1' (q=eps) ou 'N2' (q=eta). -> liste par depart."""
    oid = prep(cd); st0 = cd["initial_state"]; nodes = {}; order = []
    def info(n):
        if n in nodes: return nodes[n]
        x, st = n; o = env.out(x)
        if env.is_bad(o): r = ("T", 0.0)
        elif env.is_goal(o): r = ("T", 1.0)
        else:
            c, ns = step_nom(cd, oid, st, o); nom = (env.delta(x, c), ns)
            alt = (env.delta(x, 0), ns) if model == "N1" else (env.delta(x, 0), st)
            r = ("S", nom, alt)
        nodes[n] = r; return r
    stack = [(to_t(x), st0) for x in starts]; seen = set()
    while stack:
        n = stack.pop()
        if n in seen: continue
        seen.add(n); r = info(n)
        if r[0] == "S": stack.append(r[1]); stack.append(r[2])
    V = {n: 0.0 for n in seen}
    for _ in range(HOR):
        W = {}
        for n in seen:
            r = nodes[n]; W[n] = r[1] if r[0] == "T" else (1 - q) * V[r[1]] + q * V[r[2]]
        V = W
    return [V[(to_t(x), st0)] for x in starts]
def ctl_out(cd, env, x, HOR=80):
    oid = prep(cd); st = cd["initial_state"]
    for _ in range(HOR):
        o = env.out(x)
        if env.is_bad(o): return 0
        if env.is_goal(o): return 1
        c, st = step_nom(cd, oid, st, o); x = env.delta(x, c)
    return 0
def mc_one(cd, env, x, model, q, n, rng, HOR=80):
    oid = prep(cd); s = 0
    for _ in range(n):
        xx = to_t(x); st = cd["initial_state"]; ok = 0
        for _ in range(HOR):
            o = env.out(xx)
            if env.is_bad(o): break
            if env.is_goal(o): ok = 1; break
            c, ns = step_nom(cd, oid, st, o)
            if rng.random() < q:
                c = 0
                if model == "N2": ns = st
            xx = env.delta(xx, c); st = ns
        s += ok
    return s / n
def bundles(): return sorted(glob.glob(f"{OUT}/scoped/S0/b*"))
def core():
    res = []; coh = [0, 0]
    for d in bundles():
        cert, cd, env, S = load(d); sc = cert["scope"]; cert0 = sc["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE"
        r = dict(name=cert["name"], theta=cert["name"].split("_")[-1], cert0=cert0, nS=len(S))
        for k in (0, 1, 2): r[f"cl{k}"] = closure_k(cd, env, S, k)
        r["k0_matches_A50"] = r["cl0"] == cert0
        nom = p80(cd, env, S, "N1", 0.0); coh[1] += len(S); coh[0] += sum(abs(p - ctl_out(cd, env, x)) < 1e-12 for p, x in zip(nom, S))
        r["p0"] = sum(nom) / len(S)
        for m in ("N1", "N2"):
            for q in (0.01, 0.05, 0.2): r[f"{m}_{q}"] = sum(p80(cd, env, S, m, q)) / len(S)
        res.append(r)
    json.dump(dict(rows=res, coherence=coh), open(f"{OUT}/a58_core.json", "w"))
    print("bundles", len(res), "| coherence exact(eps=0)==ctl_out :", coh[0], "/", coh[1], "| fermeture k=0 == A50 :", sum(r["k0_matches_A50"] for r in res), "/", len(res))
def mc_work(j):
    d, x, m, q = j; cert, cd, env, S = load(d); ex = p80(cd, env, [x], m, q)[0]; r = random.Random(zlib.crc32(repr((d, x, m, q)).encode())); mcv = mc_one(cd, env, x, m, q, 10000, r)
    tol = 3 * math.sqrt(ex * (1 - ex) / 10000) + 3 / 10000; return dict(d=d, x=list(x), m=m, q=q, exact=ex, mc=mcv, ok=abs(ex - mcv) <= tol)
def mc():
    from multiprocessing import Pool
    C = [d for d in bundles() if json.load(open(d + "/certificate.json"))["scope"]["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE"]; rng = random.Random(58); pick = rng.sample(C, 20); jobs = []
    for d in pick:
        cert, cd, env, S = load(d); sx = rng.sample(sorted(S), min(3, len(S)))
        for x in sx:
            for m in ("N1", "N2"):
                for q in (0.05, 0.2): jobs.append((d, x, m, q))
    with Pool(2) as p: res = p.map(mc_work, jobs, chunksize=4)
    json.dump(res, open(f"{OUT}/a58_mc.json", "w")); print("cellules", len(res), "accord", sum(r["ok"] for r in res), "/", len(res))
if __name__ == "__main__":
    {"core": core, "mc": mc}[sys.argv[1]]()
