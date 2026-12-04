"""Addendum 48. usage: python -m orphan.a48_demo"""
import os, json, shutil, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from .verify.sign import sign_bundle
from .backends.relay6_env import relay6_env
from .a47_demo import set_c, refresh, KA
OUT = "results_margin/orphan/a48_demo.json"; HOR = 80
def reach(src):
    cj = json.load(open(f"{src}/controller.json")); cert = json.load(open(f"{src}/certificate.json")); env, m = relay6_env(cert["env"]["seed"])
    oid = {tuple(o): i for i, o in enumerate(cj["obs"])}; det = {tuple(x) for x in cj["determined"]}
    S1 = [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]; S2 = [s for s in m.states if s[4] == 0]
    levels = [list(env.starts), S1, S2]; R = []
    for S in levels:
        cells = set()
        for s in S:
            st = cj["initial_state"]; x = s
            for _ in range(HOR):
                o = env.out(x)
                if env.is_bad(o) or env.is_goal(o): break
                if o not in oid: c = 0
                else: oi = oid[o]; cells.add((st, oi)); c = cj["cmd"][st][oi]; st = cj["nxt"][st][oi]
                x = env.delta(x, c)
        R.append(cells)
    return cj, cert, det, R
def mutate(d, cls, cell, rng):
    cj = json.load(open(f"{d}/controller.json")); src = open(f"{d}/controller.c").read(); cert = json.load(open(f"{d}/certificate.json")); K = cj["n_states"]; nc = cert["claims"]["n_commands"]; k, o = cell
    if cls == "F1": v = (cj["cmd"][k][o] + 1 + rng.randrange(nc - 1)) % nc; cj["cmd"][k][o] = v; src = set_c(src, "CMD", k, o, v)
    else: v = (cj["nxt"][k][o] + 1 + rng.randrange(K - 1)) % K; cj["nxt"][k][o] = v; src = set_c(src, "NEXT", k, o, v)
    json.dump(cj, open(f"{d}/controller.json", "w"), sort_keys=True); open(f"{d}/controller.c", "w").write(src); refresh(d); sign_bundle(d, KA + ".key.json")
def one(job):
    i, src, j, cls = job; cj, cert, det, R = reach(src); d = tempfile.mkdtemp() + "/b"; shutil.copytree(src, d); cell = None; isdet = None
    if cls == "F0": refresh(d); sign_bundle(d, KA + ".key.json")
    else:
        cells = sorted(R[j]); rng = random.Random(48000 + 100 * i + 10 * j + (0 if cls == "F1" else 1))
        if not cells: shutil.rmtree(os.path.dirname(d)); return dict(i=i, name=cert["name"], j=j, cls=cls, skipped=True)
        cell = rng.choice(cells); isdet = cell in det; mutate(d, cls, cell, rng)
    p = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", d, "--pubkey", KA + ".pub.json"], capture_output=True, text=True)
    try: r = json.loads(p.stdout)
    except Exception: r = dict(verdict="FAIL", claims={})
    cl = r.get("claims", {}); failed = sorted(k for k, v in cl.items() if v.get("status") in ("MISMATCH", "INVALID")); shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    cov = [len(R[x] & det) / len(R[x]) if R[x] else None for x in range(3)]
    return dict(i=i, name=cert["name"], K=cj["n_states"], j=j, cls=cls, cell=cell, det=isdet, B2=r.get("verdict") != "PASS", failed=failed, cov=cov, nreach=[len(x) for x in R], ndet=len(det))
if __name__ == "__main__":
    P = json.load(open("results_margin/orphan/a47_population.json"))["relay6"]
    jobs = [(i, s, 0, "F0") for i, s in enumerate(P)] + [(i, s, j, c) for i, s in enumerate(P) for j in range(3) for c in ("F1", "F1n")]
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, jobs))
    json.dump(res, open(OUT, "w"), indent=1); print("ok", len(res))
