"""Builds site/index.html from the repository files. `python site/build.py` writes, `--check` regenerates and compares.
Every number on the page is computed here from files in results_margin/ or from orphan.behavior. No network, no external asset."""
import sys, os, json, glob, statistics, collections, datetime, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from orphan import behavior as B
from orphan.explore import A46, hidden_graph

R = os.path.join(ROOT, "results_margin", "orphan")
OUT = os.path.join(ROOT, "site", "index.html")

def packages():
    out = []
    for p in sorted(glob.glob(os.path.join(R, "bundles_a42", "*"))):
        raw = json.load(open(os.path.join(p, "controller.json"))); hg = hidden_graph(p)
        out.append(dict(name=os.path.basename(p), obs=raw["obs"], cmd=raw["cmd"], nxt=raw["nxt"], s0=raw["initial_state"], hidden=hg["n_hidden"]))
    return out

def numbers(pk):
    fps = {B.fingerprint(B.load(os.path.join(R, "bundles_a42", p["name"])))["fingerprint"] for p in pk}
    assert len(fps) == 1, "the six a42 packages must share one fingerprint"
    hid = [p["hidden"] for p in pk]
    seq = sorted(glob.glob(os.path.join(R, "bundles_seq", "*")))
    ref = {}; q25 = collections.defaultdict(set)
    for p in seq:
        c = json.load(open(os.path.join(p, "certificate.json"))); idx = c["env"]["idx"]; key = p.rsplit("_", 1)[1]
        task = ["first", "parity", "echo3"][idx // 4]
        if key == "t0": ref.setdefault(task, set()).add(B.fingerprint(B.load(p))["minimal_states"])
        if key == "q25": q25[task].add(B.fingerprint(B.load(p))["fingerprint"])
    assert all(len(v) == 1 for v in ref.values())
    tasks = "/".join(str(list(ref[t])[0]) for t in ("first", "parity", "echo3"))
    n_par = sum(1 for p in seq if p.rsplit("_", 1)[1] == "q25" and json.load(open(os.path.join(p, "certificate.json")))["env"]["idx"] // 4 == 1)
    r51 = json.load(open(os.path.join(R, "a51_m.json"))); t0 = {}
    for r in r51:
        if r["theta"] == "t0": t0[(r["S"], r["inst"])] = r["cov"]
    cause = collections.Counter()
    for r in r51:
        for k in ("unk", "und", "both"): cause[k] += r["cause"][k]
    unk = cause["unk"] / sum(cause.values())
    b1 = sum(r[2] for r in A46["rows"]); b2 = sum(r[1] for r in A46["rows"]); n = A46["n"] * len(A46["rows"])
    return {"@@HID_MIN@@": str(min(hid)), "@@HID_MAX@@": str(max(hid)), "@@A46_B1@@": str(b1), "@@A46_B2@@": str(b2), "@@A46_N@@": str(n),
            "@@COV_MED@@": "%.1f%%" % (100 * statistics.median(t0.values())), "@@COV_N@@": str(len(t0)), "@@UNK@@": "%.1f%%" % (100 * unk),
            "@@TASKS_REF@@": tasks + " states for first/parity/echo3", "@@N_PKG@@": str(len(seq) + len(pk)),
            "@@PARITY_Q25@@": str(n_par), "@@PARITY_Q25_N@@": str(len(q25["parity"])), "@@DATE@@": "from the files of this commit"}

def build():
    pk = packages(); nums = numbers(pk)
    expected = B.fingerprint(B.load(os.path.join(R, "bundles_a42", pk[0]["name"])))["fingerprint"]
    data = json.dumps(dict(packages=pk, expected=expected), separators=(",", ":")).replace("</", "<\\/")
    html = open(os.path.join(ROOT, "site", "template.html")).read()
    for k, v in nums.items(): html = html.replace(k, v)
    return html.replace("@@DATA@@", data), nums

if __name__ == "__main__":
    html, nums = build()
    assert "@@" not in html, "unfilled placeholder"
    if "--check" in sys.argv:
        cur = open(OUT).read(); print("OK" if cur == html else "DIFFERENT"); sys.exit(0 if cur == html else 1)
    open(OUT, "w").write(html); print("wrote", OUT, len(html), "bytes"); print(json.dumps(nums, indent=1))
