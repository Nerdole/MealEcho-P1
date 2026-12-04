"""Addendum 50 : construit les copies a portee declaree. usage: python -m orphan.a50_build
Sortie : results_margin/orphan/scoped/{S0,S1,S2}/NOM (S1,S2 : relay6 seulement). Les paquets d'origine ne sont pas modifies."""
import glob, json, os, shutil
from .backends.registry import get_env
from .backends.relay6_env import relay6_env
from .scope import make_scope
from .verify.sign import sign_bundle
KA = "results_margin/orphan/keys/A.key.json"; OUT = "results_margin/orphan/scoped"
def levels(cert):
    env = get_env(cert["env"]); L = {"S0": list(env.starts)}
    if cert["env"]["backend"] == "relay6":
        _, m = relay6_env(cert["env"]["seed"]); L["S1"] = [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]; L["S2"] = [s for s in m.states if s[4] == 0]
    return env, L
if __name__ == "__main__":
    B = sorted(glob.glob("results_margin/orphan/bundles/*/")) + sorted(glob.glob("results_margin/orphan/bundles_seq/*/")) + sorted(glob.glob("results_margin/taxi/bundles/*/")); n = 0
    shutil.rmtree(OUT, ignore_errors=True)
    for b in [x.rstrip("/") for x in B]:
        cert = json.load(open(b + "/certificate.json")); cd = json.load(open(b + "/controller.json")); env, L = levels(cert)
        for lv, D in L.items():
            d = f"{OUT}/{lv}/{cert['name']}"; shutil.copytree(b, d)
            for f in ("signature.json",): 
                if os.path.exists(f"{d}/{f}"): os.remove(f"{d}/{f}")
            c = json.load(open(d + "/certificate.json")); c["scope"] = make_scope(cd, env, D); json.dump(c, open(d + "/certificate.json", "w"), sort_keys=True, indent=1); sign_bundle(d, KA); n += 1
    print("copies:", n)
