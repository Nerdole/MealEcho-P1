"""Manifeste signe des fichiers geles (Addendum 33) et freeze-check."""
import os, json, glob, hashlib, base64
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.exceptions import InvalidSignature
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAN = os.path.join(os.path.dirname(__file__), "manifest.json")
PATTERNS = ["orphan/core/*.py", "orphan/compilation/c.py", "orphan/compilation/verify_c.py", "orphan/target/cortexm.py", "orphan/target/timing.py", "orphan/verify/*.py", "orphan/freeze/golden.py", "orphan/freeze/check.py", "orphan/freeze/golden.json", "orphan/cli.py", "orphan/SPEC.md"]
def files():
    return sorted({os.path.relpath(p, ROOT) for pat in PATTERNS for p in glob.glob(os.path.join(ROOT, pat))})
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def _canon(version, fl): return json.dumps(dict(version=version, files=fl), sort_keys=True, separators=(",", ":")).encode()
def make(keyfile, version="1.0"):
    k = json.load(open(keyfile)); sk = ed25519.Ed25519PrivateKey.from_private_bytes(base64.b64decode(k["private_key_b64"]))
    pub = sk.public_key().public_bytes_raw(); fl = {f: sha(os.path.join(ROOT, f)) for f in files()}
    json.dump(dict(version=version, files=fl, key_id=hashlib.sha256(pub).hexdigest(), signature=base64.b64encode(sk.sign(_canon(version, fl))).decode()), open(MAN, "w"), indent=1, sort_keys=True)
    return len(fl)
def check(pubkey, golden=True):
    """-> (ok, [raisons])"""
    try:
        k = json.load(open(pubkey)); raw = base64.b64decode(k["public_key_b64"], validate=True); assert len(raw) == 32 and k.get("key_id") == hashlib.sha256(raw).hexdigest() and k.get("alg") == "ed25519"
    except Exception: return False, ["cle de confiance invalide"]
    try:
        m = json.load(open(MAN)); assert isinstance(m, dict) and set(m) == {"version", "files", "key_id", "signature"} and isinstance(m["files"], dict) and isinstance(m["version"], str)
        assert all(isinstance(a, str) and isinstance(b, str) for a, b in m["files"].items())
        ed25519.Ed25519PublicKey.from_public_bytes(raw).verify(base64.b64decode(m["signature"], validate=True), _canon(m["version"], m["files"]))
        assert m["key_id"] == k["key_id"]
    except InvalidSignature: return False, ["signature du manifeste invalide"]
    except Exception: return False, ["manifeste illisible ou mal forme"]
    bad = []
    for f, h in m["files"].items():
        p = os.path.join(ROOT, f)
        if not os.path.isfile(p) or sha(p) != h: bad.append(f"modifie ou absent: {f}")
    extra = sorted(set(files()) - set(m["files"]))
    bad += [f"fichier gele non liste: {f}" for f in extra]
    if bad: return False, bad
    if golden:
        from .golden import check as gcheck
        n, g = gcheck()
        if g: return False, [f"vecteurs dores divergents: {g[:3]}"]
    return True, []
