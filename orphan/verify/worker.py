"""Travailleur sandboxe : lit {cert, cd, ed, min_timeout} sur stdin, ecrit {claims} sur stdout. N'importe ni GRU, ni extraction."""
import sys, json, os
def main():
    fault = os.environ.get("ORPHAN_TEST_WORKER_FAULT") if os.environ.get("ORPHAN_TEST_MODE") == "1" else None
    if fault == "segv":
        import ctypes; ctypes.string_at(0)
    if fault == "loop":
        while True: pass
    if fault == "oom":
        x = []
        while True: x.append(bytearray(50_000_000))
    req = json.loads(sys.stdin.read())
    from .heavy import heavy_claims
    out = heavy_claims(req["cert"], req["cd"], req["ed"], req.get("min_timeout", 120))
    if fault == "garbage": print("}{ not json"); return
    print(json.dumps({"claims": {k: list(v) for k, v in out.items()}}))
