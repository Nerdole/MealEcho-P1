"""Signature Ed25519 de paquets (Addendum 30)."""
import json, os, base64, hashlib
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
SIGNED = ("controller.json", "edges.json", "controller.c", "certificate.json")
def _sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def key_id(pub_raw): return hashlib.sha256(pub_raw).hexdigest()
def keygen(prefix, seed32=None):
    sk = ed25519.Ed25519PrivateKey.from_private_bytes(seed32) if seed32 else ed25519.Ed25519PrivateKey.generate()
    raw = sk.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption()); pub = sk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    json.dump(dict(alg="ed25519", private_key_b64=base64.b64encode(raw).decode()), open(prefix + ".key.json", "w")); os.chmod(prefix + ".key.json", 0o600)
    json.dump(dict(alg="ed25519", public_key_b64=base64.b64encode(pub).decode(), key_id=key_id(pub)), open(prefix + ".pub.json", "w"))
def payload_text(path, kid, signed_at=None):
    d = dict(version=1, name=json.load(open(f"{path}/certificate.json"))["name"], key_id=kid, files={f: _sha(f"{path}/{f}") for f in SIGNED})
    if signed_at is not None: d["version"] = 2; d["signed_at"] = signed_at   # Addendum 35 : date declaree par le signataire
    return json.dumps(d, sort_keys=True, separators=(",", ":"))
def sign_bundle(path, keyfile, signed_at=None):
    k = json.load(open(keyfile)); sk = ed25519.Ed25519PrivateKey.from_private_bytes(base64.b64decode(k["private_key_b64"]))
    pub = sk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw); kid = key_id(pub); text = payload_text(path, kid, signed_at)
    json.dump(dict(alg="ed25519", key_id=kid, payload=text, signature=base64.b64encode(sk.sign(text.encode())).decode()), open(f"{path}/signature.json", "w"), sort_keys=True)
