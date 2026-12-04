"""Vecteurs dores (Addendum 33). capture() n'est execute qu'une fois, avant toute modification du jalon."""
import os, json, glob, random, shutil, tempfile, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GOLD = os.path.join(os.path.dirname(__file__), "golden.json"); KEYS = f"{ROOT}/results_margin/orphan/keys"
def _bundles():
    rel = sorted(os.listdir(f"{ROOT}/results_margin/orphan/bundles")); seq = sorted(os.listdir(f"{ROOT}/results_margin/orphan/bundles_seq")); r = random.Random(33033)
    return [("bundles", n) for n in r.sample(rel, 20)] + [("bundles_seq", n) for n in r.sample(seq, 20)]
def _run(items, verify):
    out = []; tmp = tempfile.mkdtemp()
    try:
        for i, (d, n) in enumerate(items):
            src = f"{ROOT}/results_margin/orphan/{d}/{n}"; res = verify(src, None); out.append(dict(id=f"{d}/{n}", mode="nokey", **_norm(res)))
        from ..verify.sign import sign_bundle
        for d, n in [items[0], items[1], items[20], items[21]]:
            dst = f"{tmp}/{d}_{n}"; shutil.copytree(f"{ROOT}/results_margin/orphan/{d}/{n}", dst); sign_bundle(dst, f"{KEYS}/A.key.json")
            out.append(dict(id=f"{d}/{n}", mode="signedA", **_norm(verify(dst, f"{KEYS}/A.pub.json"))))
    finally: shutil.rmtree(tmp, ignore_errors=True)
    return out
def _norm(r): return dict(verdict=r["verdict"], claims={k: [v["status"], v["detail"]] for k, v in r["claims"].items()})
def run_all():
    from ..verify.verifier import verify_bundle
    return _run(_bundles(), lambda p, k: verify_bundle(p, pubkey=k))
def capture():
    json.dump(run_all(), open(GOLD, "w"), indent=1, sort_keys=True); print("golden ecrit:", len(json.load(open(GOLD))))
def check():
    gold = json.load(open(GOLD)); now = run_all(); bad = [(g["id"], g["mode"]) for g, n in zip(gold, now) if g != n]
    return len(gold), bad
if __name__ == "__main__": capture() if sys.argv[1] == "capture" else print(check())
