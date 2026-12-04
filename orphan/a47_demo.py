"""Addendum 47. usage: python -m orphan.a47_demo"""
import os, re, json, shutil, random, subprocess, sys, tempfile, hashlib, ctypes, glob
from concurrent.futures import ThreadPoolExecutor
from .verify.sign import sign_bundle
KA = "results_margin/orphan/keys/A"; KB = "results_margin/orphan/keys/B"; OUT = "results_margin/orphan/a47_demo.json"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def pick(root, n):
    L = []
    for d in sorted(glob.glob(root + "/*/")):
        try:
            if json.load(open(d + "controller.json"))["n_states"] >= 3: L.append(d.rstrip("/"))
        except Exception: pass
    idx = sorted({round(i * (len(L) - 1) / (n - 1)) for i in range(n)}); return [L[i] for i in idx]
def refresh(d):
    c = json.load(open(f"{d}/certificate.json")); c["files"] = {f: sha(f"{d}/{f}") for f in c["files"] if os.path.exists(f"{d}/{f}")}
    json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
def set_c(src, table, k, o, v):
    m = re.search(r"(_" + table + r"\[\d+\]\[\d+\] = \{\n)((?:    \{[^}]*\},?\n)+)", src); rows = m.group(2).split("\n")[:-1]
    r = re.search(r"\{([^}]*)\}", rows[k]); vals = [x.strip() for x in r.group(1).split(",")]; vals[o] = str(v)
    rows[k] = rows[k][:r.start(1)] + ", ".join(vals) + rows[k][r.end(1):]
    return src[:m.start(2)] + "\n".join(rows) + "\n" + src[m.end(2):]
def mutate(d, cls, rng):
    cj = json.load(open(f"{d}/controller.json")); src = open(f"{d}/controller.c").read(); ej = json.load(open(f"{d}/edges.json")); cert = json.load(open(f"{d}/certificate.json"))
    K = cj["n_states"]; O = len(cj["obs"]); det = {tuple(x) for x in cj["determined"]}; nc = cert["claims"]["n_commands"]
    cell = None; isdet = None
    if cls in ("F1", "F1n", "F2", "F2n", "F4"):
        cells = sorted(det) if cls == "F4" else [(k, o) for k in range(K) for o in range(O)]; cell = rng.choice(cells); isdet = cell in det; k, o = cell
        newc = (cj["cmd"][k][o] + 1 + rng.randrange(nc - 1)) % nc; newn = (cj["nxt"][k][o] + 1 + rng.randrange(K - 1)) % K
        if cls in ("F1", "F4"):
            cj["cmd"][k][o] = newc; src = set_c(src, "CMD", k, o, newc); json.dump(cj, open(f"{d}/controller.json", "w"), sort_keys=True); open(f"{d}/controller.c", "w").write(src)
            if cls == "F4":
                for e in ej["edges"]:
                    if cj["assign"][e[0]] == k and e[1] == o: e[2] = [newc]
                json.dump(ej, open(f"{d}/edges.json", "w"), sort_keys=True)
        elif cls == "F1n": cj["nxt"][k][o] = newn; src = set_c(src, "NEXT", k, o, newn); json.dump(cj, open(f"{d}/controller.json", "w"), sort_keys=True); open(f"{d}/controller.c", "w").write(src)
        elif cls == "F2": open(f"{d}/controller.c", "w").write(set_c(src, "CMD", k, o, newc))
        elif cls == "F2n": open(f"{d}/controller.c", "w").write(set_c(src, "NEXT", k, o, newn))
    elif cls == "F3": open(f"{d}/controller.c", "w").write(src + "\n/* note */\n")
    elif cls in ("F5a", "F5b"):
        if cls == "F5a": cert["claims"]["thumb_text"] = 20
        else: cert["claims"]["K"] = cert["claims"]["K"] - 1
        json.dump(cert, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
    refresh(d); sign_bundle(d, KB + ".key.json" if cls == "F6" else KA + ".key.json")
    return cell, isdet
def b0(d, name, ref, rs):
    td = tempfile.mkdtemp(); c = f"{td}/m.c"; so = f"{td}/m.so"; shutil.copy(f"{d}/controller.c", c)
    r = subprocess.run(["gcc", "-std=c99", "-O2", "-shared", "-fPIC", c, "-o", so], capture_output=True, text=True)
    if r.returncode: shutil.rmtree(td); return True, True
    lib = ctypes.CDLL(so); step = lib[f"{name}_step"]; step.argtypes = [ctypes.POINTER(ctypes.c_uint), ctypes.c_uint]; step.restype = ctypes.c_uint
    K = ref["n_states"]; O = len(ref["obs"]); bad = set()
    for k in range(K):
        for o in range(O):
            st = ctypes.c_uint(k); out = step(ctypes.byref(st), o)
            if out != ref["cmd"][k][o] or st.value != ref["nxt"][k][o]: bad.add((k, o))
    shutil.rmtree(td); samp = {(rs.randrange(K), rs.randrange(O)) for _ in range(100)}
    return bool(bad), bool(bad & samp)
def one(job):
    dom, i, src, cls = job; d = tempfile.mkdtemp() + "/b"; shutil.copytree(src, d); rng = random.Random(47000 + i); rs = random.Random(98000 + i)
    ref = json.load(open(f"{src}/controller.json")); name = json.load(open(f"{src}/certificate.json"))["name"]
    if cls == "F0": refresh(d); sign_bundle(d, KA + ".key.json"); cell = isdet = None
    else: cell, isdet = mutate(d, cls, rng)
    p = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", d, "--pubkey", KA + ".pub.json"], capture_output=True, text=True)
    try: r = json.loads(p.stdout)
    except Exception: r = dict(verdict="FAIL", claims={})
    cl = r.get("claims", {}); failed = sorted(k for k, v in cl.items() if v.get("status") in ("MISMATCH", "INVALID"))
    be, bs = b0(d, name, ref, rs); shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    return dict(dom=dom, i=i, name=name, K=ref["n_states"], cls=cls, cell=cell, det=isdet, B2=r.get("verdict") != "PASS", B1=not all(cl.get(k, {}).get("status") == "VERIFIED" for k in ("authenticity", "integrity")), B0e=be, B0s=bs, failed=failed)
CLASSES = ("F0", "F1", "F1n", "F2", "F2n", "F3", "F4", "F5a", "F5b", "F6")
if __name__ == "__main__":
    pops = [("relay6", pick("results_margin/orphan/bundles", 40)), ("seqmem2", pick("results_margin/orphan/bundles_seq", 20))]
    json.dump({d: p for d, p in pops}, open("results_margin/orphan/a47_population.json", "w"), indent=1)
    jobs = [(dom, i, s, c) for dom, P in pops for i, s in enumerate(P) for c in CLASSES]
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, jobs))
    json.dump(res, open(OUT, "w"), indent=1); print("ok", len(res))
