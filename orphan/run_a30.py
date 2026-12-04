"""Addendum 30 : S1, S2, S3, S5, S6. usage: python -m orphan.run_a30"""
import os, json, shutil, random, tempfile, hashlib
from .verify.verifier import verify_bundle
from .verify.sign import sign_bundle
KA, KB = "results_margin/orphan/keys/A", "results_margin/orphan/keys/B"; SRC = ["results_margin/orphan/bundles", "results_margin/orphan/bundles_seq"]
wd = tempfile.mkdtemp(); names = []
for s in SRC:
    for n in sorted(os.listdir(s)): shutil.copytree(f"{s}/{n}", f"{wd}/{n}"); names.append(n)
print("paquets", len(names), flush=True)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
# S6 determinisme + S1
det = 0
for n in names:
    sign_bundle(f"{wd}/{n}", KA + ".key.json"); a = open(f"{wd}/{n}/signature.json", "rb").read(); sign_bundle(f"{wd}/{n}", KA + ".key.json"); det += (a == open(f"{wd}/{n}/signature.json", "rb").read())
print("S6 deterministe:", det, "/", len(names), flush=True)
r1 = [verify_bundle(f"{wd}/{n}", pubkey=KA + ".pub.json") for n in names]; print("S1 authenticity VERIFIED & PASS:", sum(r["claims"]["authenticity"]["status"] == "VERIFIED" and r["verdict"] == "PASS" for r in r1), "/", len(names), flush=True)
# S2
r2 = [verify_bundle(f"{wd}/{n}", pubkey=KB + ".pub.json") for n in names]; print("S2 mauvaise cle MISMATCH & FAIL:", sum(r["claims"]["authenticity"]["status"] == "MISMATCH" and r["verdict"] == "FAIL" for r in r2), "/", len(names), flush=True)
un = 0
for s in SRC:
    for n in sorted(os.listdir(s)): r = verify_bundle(f"{s}/{n}", pubkey=KA + ".pub.json"); un += (r["verdict"] == "FAIL" and r["claims"]["authenticity"]["status"] == "MISMATCH")
print("S2 non signes + cle A -> FAIL:", un, "/", len(names), flush=True)
# S7 : sans cle
r7 = [verify_bundle(f"{s}/{n}") for s in SRC for n in sorted(os.listdir(s))]; print("S7 sans cle PASS:", sum(r["verdict"] == "PASS" for r in r7), "/", len(r7), "| authenticity:", set(r["claims"]["authenticity"]["status"] for r in r7), flush=True)
# S3
rng = random.Random(30030); pick = rng.sample(names, 60); ok3 = tot3 = 0; fails = []
for n in pick:
    for f in ("controller.json", "edges.json", "controller.c", "certificate.json"):
        for mode in ("keep", "refresh"):
            d = f"{wd}/_t_{n}_{f}_{mode}"; shutil.copytree(f"{wd}/{n}", d); open(f"{d}/{f}", "ab").write(b"\n/* */" if f.endswith(".c") else b" ")
            if mode == "refresh" and f != "certificate.json":
                c = json.load(open(f"{d}/certificate.json")); c["files"][f] = sha(f"{d}/{f}"); json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
            r = verify_bundle(d, pubkey=KA + ".pub.json"); tot3 += 1; good = r["claims"]["authenticity"]["status"] == "MISMATCH" and r["verdict"] == "FAIL"; ok3 += good
            if not good: fails.append((n, f, mode, r["claims"]["authenticity"]))
            shutil.rmtree(d)
print("S3 falsifications apres signature detectees:", ok3, "/", tot3, "| echecs:", fails[:3], flush=True)
# S5
ok5 = 0
for k in range(60):
    x, y = rng.sample(names, 2); d = f"{wd}/_s_{k}"; shutil.copytree(f"{wd}/{y}", d); shutil.copy(f"{wd}/{x}/signature.json", f"{d}/signature.json")
    r = verify_bundle(d, pubkey=KA + ".pub.json"); ok5 += (r["claims"]["authenticity"]["status"] == "MISMATCH" and r["verdict"] == "FAIL"); shutil.rmtree(d)
print("S5 permutation de signatures MISMATCH:", ok5, "/ 60", flush=True)
