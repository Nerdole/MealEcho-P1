"""Addendum 30, S4. usage: python -m orphan.fuzz.sigfuzz"""
import os, sys, json, random, shutil, subprocess, base64, time, tempfile
from concurrent.futures import ThreadPoolExecutor
from ..verify.sign import sign_bundle
SEED = 30030; KA = "results_margin/orphan/keys/A"; ROOT = "results_margin/orphan"; OUT = tempfile.mkdtemp(); ALLOWED = {"VERIFIED", "MISMATCH", "INVALID", "SKIPPED_TOOL_MISSING", "NOT_RECHECKED_TIMEOUT", "NOT_VERIFIABLE_FROM_BUNDLE", "NOT_TESTED", "NOT_CHECKED_NO_TRUSTED_KEY", "SKIPPED_NO_SANDBOX_REQUESTED", "NOT_CLAIMED_COMPUTED"}
rng = random.Random(SEED); rel = sorted(os.listdir(f"{ROOT}/bundles")); seq = sorted(os.listdir(f"{ROOT}/bundles_seq"))
base = [f"{ROOT}/bundles/{n}" for n in rng.sample(rel, 10)] + [f"{ROOT}/bundles_seq/{n}" for n in rng.sample(seq, 10)]
def b64(b): return base64.b64encode(b).decode()
def sig_ops(sg, raw):
    ops = [("sig:empty", lambda: ""), ("sig:truncate", lambda: raw[: rng.randrange(1, len(raw))].decode(errors="ignore")), ("sig:invalid_json", lambda: raw.decode()[:-1] + ",,}"), ("sig:root_list", lambda: "[]"), ("sig:root_null", lambda: "null"), ("sig:deep", lambda: "[" * 200000 + "]" * 200000), ("sig:giant", lambda: json.dumps({"a": "0" * 200_000})), ("sig:nonutf8", lambda: None)]
    for k in ("alg", "key_id", "payload", "signature"):
        ops.append((f"sig:missing:{k}", lambda k=k: json.dumps({x: v for x, v in sg.items() if x != k})))
        for bi, bv in enumerate([None, 5, [], {}, True, 1.5]): ops.append((f"sig:badtype:{k}:{bi}", lambda k=k, bv=bv: json.dumps(dict(sg, **{k: bv}))))
    for a in ("none", "ED25519", "rsa", "", "ed25519 "): ops.append((f"sig:alg:{a!r}", lambda a=a: json.dumps(dict(sg, alg=a))))
    sigb = base64.b64decode(sg["signature"])
    ops += [("sig:keyid_other", lambda: json.dumps(dict(sg, key_id="0" * 64))), ("sig:b64_invalid", lambda: json.dumps(dict(sg, signature="!!!notbase64!!!"))), ("sig:len63", lambda: json.dumps(dict(sg, signature=b64(sigb[:63])))), ("sig:len65", lambda: json.dumps(dict(sg, signature=b64(sigb + b"\0")))),
            ("sig:bitflip", lambda: json.dumps(dict(sg, signature=b64(bytes([sigb[0] ^ 1]) + sigb[1:])))), ("sig:payload_mod", lambda: json.dumps(dict(sg, payload=sg["payload"].replace('"version":1', '"version":2')))), ("sig:payload_empty", lambda: json.dumps(dict(sg, payload=""))),
            ("sig:extra_key", lambda: json.dumps(dict(sg, extra="x"))), ("sig:payload_huge", lambda: json.dumps(dict(sg, payload="x" * 200_000)))]
    return ops
def key_ops():
    pub = json.load(open(KA + ".pub.json"))
    return [("key:empty", ""), ("key:short", json.dumps(dict(pub, public_key_b64=b64(b"short")))), ("key:b64_invalid", json.dumps(dict(pub, public_key_b64="***"))), ("key:invalid_json", "{{"), ("key:alg_other", json.dumps(dict(pub, alg="rsa"))),
            ("key:keyid_incoherent", json.dumps(dict(pub, key_id="1" * 64))), ("key:root_list", "[]"), ("key:missing_field", json.dumps({"alg": "ed25519"})), ("key:giant", "0" * 200_000), ("key:deep", "[" * 200000 + "]" * 200000)]
cases = []
for bi, src in enumerate(base):
    d0 = f"{OUT}/b{bi}"; shutil.copytree(src, d0); sign_bundle(d0, KA + ".key.json"); raw = open(f"{d0}/signature.json", "rb").read(); sg = json.loads(raw)
    for nm, fn in rng.sample(sig_ops(sg, raw), 22):
        d = f"{OUT}/c{len(cases)}"; shutil.copytree(d0, d); t = fn()
        if t is None: open(f"{d}/signature.json", "ab").write(b"\xff\xfe")
        else: open(f"{d}/signature.json", "w").write(t)
        cases.append((nm, d, KA + ".pub.json"))
    for nm, txt in key_ops():
        d = f"{OUT}/c{len(cases)}"; shutil.copytree(d0, d); kp = f"{OUT}/k{len(cases)}.json"; open(kp, "w").write(txt); cases.append((nm, d, kp))
    d = f"{OUT}/c{len(cases)}"; shutil.copytree(d0, d); cases.append(("key:is_directory", d, d)); cases.append(("key:nonexistent", d, f"{OUT}/nope.json")); cases.append(("key:missing_arg", d, "__MISSING__"))
def run(c):
    nm, d, kp = c; t0 = time.time(); cmd = [sys.executable, "-m", "orphan.cli", "verify", d] + ([] if kp == "__MISSING__" else ["--pubkey", kp]) if kp != "__MISSING__" else [sys.executable, "-m", "orphan.cli", "verify", d, "--pubkey"]
    try: p = subprocess.run(cmd, capture_output=True, text=True, timeout=150)
    except subprocess.TimeoutExpired: return dict(op=nm, defect="TIMEOUT")
    r = dict(op=nm, rc=p.returncode, secs=round(time.time() - t0, 2))
    if p.returncode not in (0, 1): r["defect"] = f"EXIT{p.returncode}"; return r
    try:
        j = json.loads(p.stdout); assert j["verdict"] in ("PASS", "FAIL") and all(c_["status"] in ALLOWED for c_ in j["claims"].values()); r["verdict"] = j["verdict"]; r["auth"] = j["claims"].get("authenticity", {}).get("status")
    except Exception as e: r["defect"] = "BAD_OUTPUT:" + type(e).__name__; return r
    return r
with ThreadPoolExecutor(2) as ex: R = list(ex.map(run, cases))
json.dump(R, open(f"{ROOT}/sigfuzz.json", "w"))
import collections
print("cas", len(R), "| defauts", sum("defect" in r for r in R), "| authenticity VERIFIED sur cas alteres:", sum(r.get("auth") == "VERIFIED" for r in R), "| verdict PASS sur cas alteres:", sum(r.get("verdict") == "PASS" for r in R))
print("statuts authenticity:", dict(collections.Counter(r.get("auth") for r in R)), "| temps max", max(r.get("secs", 0) for r in R))
print("VERIFIED:", [r["op"] for r in R if r.get("auth") == "VERIFIED"][:5])
