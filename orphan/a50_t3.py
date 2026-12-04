"""Addendum 50 T3. usage: python -m orphan.a50_t3"""
import glob, json, random, subprocess, sys
from .backends.relay6_env import relay6_env
from .scope import check_start
OUT = "results_margin/orphan/a50_t3.json"
if __name__ == "__main__":
    R = dict(main=dict(inn=[0, 0], out=[0, 0]), extra=dict(inn=[0, 0], out=[0, 0]), cli=[], errors=[])
    pop = [p.rstrip("/").split("/")[-1] for p in json.load(open("results_margin/orphan/a47_population.json"))["relay6"]]
    for name in pop:
        cert = json.load(open(f"results_margin/orphan/scoped/S0/{name}/certificate.json")); _, m = relay6_env(cert["env"]["seed"]); rng = random.Random("t3-" + name)
        S0 = {tuple(x) for x in cert["scope"]["domain"]["starts"]}; S1 = [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]; S2 = [s for s in m.states if s[4] == 0]
        for lv, D, inn, out, key in (("S1", S1, S1, [s for s in S2 if s not in set(S1)], "main"), ("S0", sorted(S0), sorted(S0), [s for s in S1 if s not in S0], "extra")):
            b = f"results_margin/orphan/scoped/{lv}/{name}"
            xs_in = [rng.choice(inn) for _ in range(25 if key == "main" else 4)] if key == "main" else list(inn); xs_out = [rng.choice(out) for _ in range(25)]
            for x in xs_in:
                v = check_start(b, list(x)); R[key]["inn"][1] += 1; R[key]["inn"][0] += v == "IN_SCOPE"
                if v != "IN_SCOPE": R["errors"].append((b, x, v))
            for x in xs_out:
                v = check_start(b, list(x)); R[key]["out"][1] += 1; R[key]["out"][0] += v == "OUT_OF_SCOPE"
                if v != "OUT_OF_SCOPE": R["errors"].append((b, x, v))
    # chemin CLI : 20 appels
    b = f"results_margin/orphan/scoped/S1/{pop[0]}"; cert = json.load(open(b + "/certificate.json")); S = cert["scope"]["domain"]["starts"]
    _, m0 = relay6_env(cert["env"]["seed"]); S1s = {tuple(x) for x in S}; O = [list(s) for s in m0.states if s[4] == 0 and tuple(s) not in S1s][:10]; print("S1 n =", len(S), "hors S1 dispo =", len(O))
    for x, exp in [(S[i % len(S)], "IN_SCOPE") for i in range(10)] + [(O[i % len(O)], "OUT_OF_SCOPE") for i in range(10)]:
        p = subprocess.run([sys.executable, "-m", "orphan.scope", "check-start", b, json.dumps(x)], capture_output=True, text=True); R["cli"].append(p.stdout.strip() == exp)
    json.dump(R, open(OUT, "w"), indent=1); print(R["main"], R["extra"], "cli:", sum(R["cli"]), "/", len(R["cli"]), "erreurs:", len(R["errors"]), R["errors"][:3])
