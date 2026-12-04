"""Addendum 58 etape 2 : copies signees avec scope.disturbance. usage: python -m orphan.a58_build -> results_margin/orphan/scoped_d/S0/NOM (a partir de scoped/S0/b*)."""
import glob, json, os, shutil
from .backends.registry import get_env
from .a58_scope import make_disturbance
from .scope import to_t
from .verify.sign import sign_bundle
KA = "results_margin/orphan/keys/A.key.json"; OUT = "results_margin/orphan/scoped_d/S0"
if __name__ == "__main__":
    shutil.rmtree("results_margin/orphan/scoped_d", ignore_errors=True); n = 0
    for b in sorted(glob.glob("results_margin/orphan/scoped/S0/b*")):
        d = f"{OUT}/{os.path.basename(b)}"; shutil.copytree(b, d); os.remove(d + "/signature.json")
        c = json.load(open(d + "/certificate.json")); cd = json.load(open(d + "/controller.json")); env = get_env(c["env"]); c["scope"]["disturbance"] = make_disturbance(cd, env, [to_t(x) for x in c["scope"]["domain"]["starts"]])
        json.dump(c, open(d + "/certificate.json", "w"), sort_keys=True, indent=1); sign_bundle(d, KA); n += 1
    print("copies:", n)
