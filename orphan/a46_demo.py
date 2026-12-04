"""Addendum 46. usage: python -m orphan.a46_demo"""
import os, re, json, shutil, random, subprocess, sys, tempfile, hashlib, ctypes
from concurrent.futures import ThreadPoolExecutor
from .verify.sign import sign_bundle
SRC = "results_margin/taxi/bundles"; KA = "results_margin/orphan/keys/A"; KB = "results_margin/orphan/keys/B"; OUT = "results_margin/taxi/a46_demo.json"
NAMES = [f"taxi_B_{s}" for s in range(200, 220)] + [f"taxi_A_{s}" for s in range(300, 320)]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def refresh(d):
    c = json.load(open(f"{d}/certificate.json")); c["files"] = {f: sha(f"{d}/{f}") for f in ("controller.json", "edges.json", "controller.c")}
    json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
def cmd_row(src):
    m = re.search(r"_CMD\[1\]\[(\d+)\] = \{\n    \{([^}]*)\}", src); return m
def set_c_entry(src, o, v):
    m = cmd_row(src); vals = [x.strip() for x in m.group(2).split(",")]; vals[o] = str(v)
    return src[:m.start(2)] + ", ".join(vals) + src[m.end(2):]
def mutate(d, name, cls, rng):
    cj = json.load(open(f"{d}/controller.json")); src = open(f"{d}/controller.c").read(); ej = json.load(open(f"{d}/edges.json")); o = rng.randrange(len(cj["cmd"][0])); old = cj["cmd"][0][o]; new = (old + 1 + rng.randrange(5)) % 6
    if cls in ("F1", "F4"):
        cj["cmd"][0][o] = new; src = set_c_entry(src, o, new); json.dump(cj, open(f"{d}/controller.json", "w"), sort_keys=True); open(f"{d}/controller.c", "w").write(src)
        if cls == "F4":
            for e in ej["edges"]:
                if e[1] == o: e[2] = [new]
            json.dump(ej, open(f"{d}/edges.json", "w"), sort_keys=True)
    elif cls == "F2": open(f"{d}/controller.c", "w").write(set_c_entry(src, o, new))
    elif cls == "F3": open(f"{d}/controller.c", "w").write(src + "\n/* note */\n")
    elif cls == "F5":
        c = json.load(open(f"{d}/certificate.json")); c["claims"]["thumb_text"] = 20; json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
    refresh(d); sign_bundle(d, KB + ".key.json" if cls == "F6" else KA + ".key.json")
    return o
def b0(d, name, ref_cmd, rng_s):
    td = tempfile.mkdtemp(); c = f"{td}/m.c"; so = f"{td}/m.so"; shutil.copy(f"{d}/controller.c", c)
    r = subprocess.run(["gcc", "-std=c99", "-O2", "-shared", "-fPIC", c, "-o", so], capture_output=True, text=True)
    if r.returncode: shutil.rmtree(td); return True, True
    lib = ctypes.CDLL(so); step = lib[f"{name}_step"]; step.argtypes = [ctypes.POINTER(ctypes.c_uint), ctypes.c_uint]; step.restype = ctypes.c_uint
    out = [step(ctypes.byref(ctypes.c_uint(0)), o) for o in range(len(ref_cmd))]; shutil.rmtree(td)
    bad = [i for i in range(len(ref_cmd)) if out[i] != ref_cmd[i]]; samp = [rng_s.randrange(len(ref_cmd)) for _ in range(100)]
    return bool(bad), any(i in set(bad) for i in samp)
def one(job):
    i, name, cls = job; d = tempfile.mkdtemp() + "/b"; shutil.copytree(f"{SRC}/{name}", d); rng = random.Random(46000 + i); rs = random.Random(46000 + i)
    ref = json.load(open(f"{SRC}/{name}/controller.json"))["cmd"][0]
    if cls == "F0": refresh(d); sign_bundle(d, KA + ".key.json"); o = None
    else: o = mutate(d, name, cls, rng)
    p = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", d, "--pubkey", KA + ".pub.json"], capture_output=True, text=True)
    try: r = json.loads(p.stdout)
    except Exception: r = dict(verdict="FAIL", claims={})
    cl = r.get("claims", {}); failed = sorted(k for k, v in cl.items() if v.get("status") in ("MISMATCH", "INVALID"))
    be, bs = b0(d, name, ref, rs); shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    return dict(i=i, name=name, cls=cls, obs=o, B2=r.get("verdict") != "PASS", B1=not all(cl.get(k, {}).get("status") == "VERIFIED" for k in ("authenticity", "integrity")), B0e=be, B0s=bs, failed=failed)
if __name__ == "__main__":
    jobs = [(i, n, c) for i, n in enumerate(NAMES) for c in ("F0", "F1", "F2", "F3", "F4", "F5", "F6")]
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, jobs))
    json.dump(res, open(OUT, "w"), indent=1); print("ok", len(res))
