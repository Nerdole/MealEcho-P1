import os, json, shutil, random, re, ast, glob, tempfile, numpy as np
from .verify.verifier import verify_bundle
import sys
B = sys.argv[1]; TAG = sys.argv[2]; SEEDV = int(sys.argv[3]); TAMP = sys.argv[4] == "1"; names = sorted(os.listdir(B)); out = dict(v1=[], v2=[])
for nme in names: out["v1"].append(dict(name=nme, **verify_bundle(f"{B}/{nme}")))
json.dump(out["v1"], open("results_margin/orphan/verify_a28_"+TAG+"_v1.json", "w"))
if not TAMP: raise SystemExit; print("v1 done", flush=True)
rng = random.Random(SEEDV); pick = rng.sample(names, 30); wd = tempfile.mkdtemp()
def tamper(kind, d, rng):
    if kind == "ctrl_json":
        c = json.load(open(f"{d}/controller.json")); k = rng.randrange(c["n_states"]); o = rng.randrange(len(c["obs"])); c["nxt"][k][o] = (c["nxt"][k][o] + 1) % max(c["n_states"], 2) if c["n_states"] > 1 else 1 - c["nxt"][k][o]; c["cmd"][k][o] = (c["cmd"][k][o] + 1) % 5 if c["n_states"] == 1 else c["cmd"][k][o]
        json.dump(c, open(f"{d}/controller.json", "w"), sort_keys=True)
    elif kind == "ctrl_c":
        s = open(f"{d}/controller.c").read(); m = list(re.finditer(r"\{[\d, ]+\}", s)); t = rng.choice(m); nums = list(re.finditer(r"\d+", t.group())); nm = rng.choice(nums); old = int(nm.group()); new = (old + 1) % 5
        s = s[:t.start() + nm.start()] + str(new) + s[t.start() + nm.end():]; open(f"{d}/controller.c", "w").write(s)
    elif kind == "cert_claim":
        c = json.load(open(f"{d}/certificate.json")); c["claims"]["succ_cert"] = 1.0 if c["claims"]["succ_cert"] < 0.999 else 0.5; json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
    elif kind == "edges":
        e = json.load(open(f"{d}/edges.json")); j = rng.randrange(len(e["edges"])); e["edges"][j][2] = [(e["edges"][j][2][0] + 1) % 5]; json.dump(e, open(f"{d}/edges.json", "w"), sort_keys=True)
    elif kind == "thumb_size":
        c = json.load(open(f"{d}/certificate.json")); c["claims"]["thumb_text"] += 4; json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
EXPECT = {"ctrl_json": ("integrity", "c_regeneration"), "ctrl_c": ("integrity", "c_regeneration"), "cert_claim": ("function",), "edges": ("fidelity_edges", "minimality", "integrity"), "thumb_size": ("implementation_thumb",)}
for nme in pick:
    for kind in EXPECT:
        d = f"{wd}/{nme}_{kind}"; shutil.copytree(f"{B}/{nme}", d)
        # pour tester la detection par les revendications (pas seulement les empreintes), on recalcule les empreintes sur les fichiers alteres (attaquant coherent) pour ctrl_json/ctrl_c/edges/cert
        tamper(kind, d, rng)
        for mode in ("hash_kept", "hash_refreshed"):
            dd = d + "_" + mode; shutil.copytree(d, dd)
            if mode == "hash_refreshed":
                from .verify.bundle import sha
                c = json.load(open(f"{dd}/certificate.json")); c["files"] = {f: sha(f"{dd}/{f}") for f in c["files"]}; json.dump(c, open(f"{dd}/certificate.json", "w"), sort_keys=True, indent=1)
            r = verify_bundle(dd, min_timeout=60); flagged = [k for k, v in r["claims"].items() if v["status"] == "MISMATCH"]
            out["v2"].append(dict(name=nme, kind=kind, mode=mode, verdict=r["verdict"], flagged=flagged, expected_hit=any(e in flagged for e in EXPECT[kind])))
json.dump(out["v2"], open("results_margin/orphan/verify_a28_"+TAG+"_v2.json", "w")); print("v2 done", flush=True)
# V3 independance
bad = []
for f in glob.glob("orphan/verify/*.py"):
    t = ast.parse(open(f).read())
    for n in ast.walk(t):
        names_ = [a.name for a in n.names] if isinstance(n, (ast.Import, ast.ImportFrom)) else []
        mod = getattr(n, "module", "") or ""
        if any(x in names_ + [mod] for x in ("GRUPolicy", "extract_model", "minimal_controller", "extract_kfid", "kfid_status", "orphan.analysis.extract", "orphan.analysis.complexity")) or "analysis.complexity" in mod or "analysis.extract" in mod or "relay6_backend" in mod: bad.append((f, mod, names_))
print("V3 imports interdits:", bad)
json.dump(bad, open("results_margin/orphan/verify_a28_"+TAG+"_v3.json", "w"))
