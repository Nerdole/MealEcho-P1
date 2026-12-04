"""Addendum 49 partie B. usage: python -m orphan.a49_demo"""
import json, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from .a48_demo import reach, mutate, KA
OUT = "results_margin/orphan/a49_demo.json"
def one(job):
    i, src, cell, lvl, cls, closure, touch, name = job; d = tempfile.mkdtemp() + "/b"; shutil.copytree(src, d); rng = random.Random(f"49-{i}-{cell[0]}-{cell[1]}-{cls}"); mutate(d, cls, cell, rng)
    p = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", d, "--pubkey", KA + ".pub.json"], capture_output=True, text=True)
    try: r = json.loads(p.stdout)
    except Exception: r = dict(verdict="FAIL", claims={})
    cl = r.get("claims", {}); failed = sorted(k for k, v in cl.items() if v.get("status") in ("MISMATCH", "INVALID")); shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    return dict(i=i, name=name, cell=cell, lvl=lvl, cls=cls, closure=closure, touch=touch, B2=r.get("verdict") != "PASS", failed=failed)
if __name__ == "__main__":
    P = json.load(open("results_margin/orphan/a47_population.json"))["relay6"]; jobs = []
    for i, src in enumerate(P):
        cj, cert, det, R = reach(src); K = cj["n_states"]; O = len(cj["obs"]); cc = cert["claims"]
        for k in range(K):
            for o in range(O):
                if (k, o) in det: continue
                lvl = 0 if (k, o) in R[0] else 1 if (k, o) in R[1] else 2 if (k, o) in R[2] else 3
                for cls in ("F1", "F1n"): jobs.append((i, src, (k, o), lvl, cls, cc["closure_status"], cc["touch"], cert["name"]))
    print("jobs:", len(jobs), flush=True)
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, jobs))
    json.dump(res, open(OUT, "w"), indent=1); print("ok", len(res), flush=True)
