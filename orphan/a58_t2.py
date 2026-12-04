"""Addendum 58 etape 2 : batterie de classes de fautes D0..D13 + controle du rapport. usage: python -m orphan.a58_t2 -> results_margin/orphan/a58_t2.json"""
import json, os, random, shutil, subprocess, sys, tempfile, copy
from concurrent.futures import ThreadPoolExecutor
from .a58_scope import canon
from .bundle_report import build, text
from .verify.sign import sign_bundle
KA = "results_margin/orphan/keys/A"; SRC = "results_margin/orphan/scoped_d/S0"; OUT = "results_margin/orphan/a58_t2.json"
CLASSES = ["D0", "D0b", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12", "D13"]; CONTROLS = {"D0", "D0b"}
def shift(s, rng): v = float(s); return "%.6f" % (v - 0.01 if v > 0.01 else v + 0.01)
def tamper(d, cls, rng):
    c = json.load(open(d + "/certificate.json")); dist = c["scope"]["disturbance"]; E = dist["entries"]; orig = canon(copy.deepcopy(dist)); resign = True
    n3 = [e for e in E if e["kind"] == "N3"]; n1 = [e for e in E if e["kind"] == "N1"]
    if cls == "D0": pass
    elif cls == "D0b": rng.shuffle(E)
    elif cls == "D1": n3[0]["closure_certified"] = not n3[0]["closure_certified"]
    elif cls == "D2": n3[1]["n_reachable_cells"] += rng.choice((-1, 1))
    elif cls == "D3": n3[0]["unknown_obs_reached"] = not n3[0]["unknown_obs_reached"]
    elif cls == "D4": n1[0]["p_min"] = shift(n1[0]["p_min"], rng)
    elif cls == "D5": n1[1]["p_mean"] = shift(n1[1]["p_mean"], rng)
    elif cls == "D6": n1[0]["eps"], n1[1]["eps"] = n1[1]["eps"], n1[0]["eps"]
    elif cls == "D7": E.remove(rng.choice(E))
    elif cls == "D8": E.append(copy.deepcopy(rng.choice(E)))
    elif cls == "D9": n1[0]["kind"] = "N4"
    elif cls == "D10": dist["protocol_id"] = "A58-2"
    elif cls == "D11": del c["scope"]["disturbance"]
    elif cls == "D12": n1[0]["p_min"] = "nan"
    elif cls == "D13": resign = False; n3[0]["closure_certified"] = not n3[0]["closure_certified"]
    json.dump(c, open(d + "/certificate.json", "w"), sort_keys=True, indent=1)
    if resign: sign_bundle(d, KA + ".key.json")
    now = canon(c["scope"]["disturbance"]) if "disturbance" in c["scope"] else None
    return dict(changed=(now != orig))
def jr(cmd):
    p = subprocess.run([sys.executable, "-m"] + cmd, capture_output=True, text=True)
    try: return json.loads(p.stdout)
    except Exception: return dict(verdict="FAIL", claims={})
def one(job):
    name, cls = job; d = tempfile.mkdtemp() + "/b"; shutil.copytree(f"{SRC}/{name}", d); info = tamper(d, cls, random.Random(f"a58-{name}-{cls}"))
    r = jr(["orphan.scope", "verify", d, "--pubkey", KA + ".pub.json", "--require-disturbance"]); f = jr(["orphan.cli", "verify", d, "--pubkey", KA + ".pub.json"])
    R = build(r, d); t = text(R); out = dict(name=name, cls=cls, changed=info["changed"], full=r.get("verdict"), frozen=f.get("verdict"), portee_verifiee=("Portee verifiee" in t), dist_label=("Sous perturbation declaree" in t and "NON nominale" in t), est=R["scope"]["established"],
                                           failed=sorted(k for k, v in r.get("claims", {}).items() if v.get("status") in ("MISMATCH", "INVALID")))
    shutil.rmtree(os.path.dirname(d), ignore_errors=True); return out
if __name__ == "__main__":
    names = sorted(os.listdir(SRC)); jobs = [(n, c) for n in names for c in CLASSES]; print("jobs", len(jobs), flush=True)
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, jobs))
    json.dump(res, open(OUT, "w")); print("ok", len(res))
