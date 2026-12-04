"""Addendum 50 T2. usage: python -m orphan.a50_t2"""
import json, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from .backends.registry import get_env
from .backends.relay6_env import relay6_env
from .scope import make_scope, dhash, to_t, to_l, status_of, ASSUMPTIONS
from .verify.sign import sign_bundle
KA = "results_margin/orphan/keys/A"; OUT = "results_margin/orphan/a50_t2.json"
CLASSES = ["C0", "C16", "C3", "C1", "C2", "C3b", "C4", "C5", "C18", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "C15"]
CONTROLS = {"C0", "C16", "C3"}; STRAT = {"C3b", "C18"}
def pick_new(cert, D):
    """un depart valide pour l'environnement, absent de D"""
    sp = cert["env"]; keys = {json.dumps(to_l(x)) for x in D}
    if sp["backend"] == "relay6":
        _, m = relay6_env(sp["seed"]); C = [s for s in m.states if s[4] == 0 and json.dumps(to_l(s)) not in keys]
    else: C = list(get_env(dict(sp, idx=(sp["idx"] + 1) % 12)).starts); C = [s for s in C if json.dumps(to_l(s)) not in keys]
    env = get_env(sp); ok = []
    for s in C:
        try: env.out(s); ok.append(s)
        except Exception: pass
    return ok[0] if ok else None
def tamper(d, cls, rng):
    cert = json.load(open(d + "/certificate.json")); cd = json.load(open(d + "/controller.json")); env = get_env(cert["env"]); sc = cert["scope"]; dm = sc["domain"]; D = [to_t(x) for x in dm["starts"]]; info = {}
    if cls in ("C0",): pass
    elif cls == "C16": rng.shuffle(dm["starts"])
    elif cls in ("C1", "C2", "C3", "C3b"):
        if len(D) < 2: return None
        i = rng.randrange(len(D)); Dn = D[:i] + D[i + 1:]
        if cls == "C1": dm["starts"] = to_l(Dn)
        elif cls == "C2": dm["starts"] = to_l(Dn); dm["n_starts"] = len(Dn)
        elif cls == "C3": cert["scope"] = make_scope(cd, env, Dn)
        else: dm["starts"] = to_l(Dn); dm["n_starts"] = len(Dn); dm["hash"] = dhash(Dn); info["differs"] = status_of(cd, env, Dn)[0] != {k: sc[k] for k in ("closure_status_D", "n_reachable_cells", "n_undeclared_reached", "unknown_obs_reached")}
    elif cls in ("C4", "C5", "C18"):
        x = pick_new(cert, D)
        if x is None: return None
        Dn = D + [x]
        if cls == "C4": dm["starts"] = to_l(Dn)
        elif cls == "C5": dm["starts"] = to_l(Dn); dm["n_starts"] = len(Dn)
        else: dm["starts"] = to_l(Dn); dm["n_starts"] = len(Dn); dm["hash"] = dhash(Dn); info["differs"] = status_of(cd, env, Dn)[0] != {k: sc[k] for k in ("closure_status_D", "n_reachable_cells", "n_undeclared_reached", "unknown_obs_reached")}
    elif cls == "C6": dm["n_starts"] += 1
    elif cls == "C7": h = dm["hash"]; dm["hash"] = ("0" if h[0] != "0" else "1") + h[1:]
    elif cls == "C8": sc["assumptions"] = sc["assumptions"][:-1]
    elif cls == "C9": sc["assumptions"] = sc["assumptions"] + ["closure_valide_hors_domaine"]
    elif cls == "C10":
        if sc["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE": sc["closure_status_D"] = "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN"; sc["n_undeclared_reached"] = 1
        else: sc["closure_status_D"] = "CERTIFIED_REACHABLE_COMPLETE"; sc["n_undeclared_reached"] = 0; sc["unknown_obs_reached"] = False
    elif cls == "C11": sc["n_reachable_cells"] += rng.choice((-1, 1))
    elif cls == "C12":
        if sc["n_undeclared_reached"] == 0: return None
        sc["n_undeclared_reached"] = 0
    elif cls == "C13": sc["protocol_id"] = "A50-2"
    elif cls == "C14": del cert["scope"]
    elif cls == "C15": dm["kind"] = "implicit"
    json.dump(cert, open(d + "/certificate.json", "w"), sort_keys=True, indent=1); sign_bundle(d, KA + ".key.json"); return info
def one(job):
    name, lv, cls = job; src = f"results_margin/orphan/scoped/{lv}/{name}"; d = tempfile.mkdtemp() + "/b"; shutil.copytree(src, d); rng = random.Random(f"t2-{name}-{cls}"); info = tamper(d, cls, rng)
    if info is None: shutil.rmtree(os.path.dirname(d), ignore_errors=True); return dict(name=name, lv=lv, cls=cls, na=True)
    p = subprocess.run([sys.executable, "-m", "orphan.scope", "verify", d, "--pubkey", KA + ".pub.json"], capture_output=True, text=True)
    try: r = json.loads(p.stdout)
    except Exception: r = dict(verdict="FAIL", claims={})
    failed = sorted(k for k, v in r.get("claims", {}).items() if v.get("status") in ("MISMATCH", "INVALID")); stock = [k for k in failed if not k.startswith("scope_")]
    rep = subprocess.run([sys.executable, "-m", "orphan.bundle_report", d, "--pubkey", KA + ".pub.json", "--format", "json"], capture_output=True, text=True)
    try: R = json.loads(rep.stdout)
    except Exception: R = None
    shutil.rmtree(os.path.dirname(d), ignore_errors=True)
    return dict(name=name, lv=lv, cls=cls, na=False, detected=r.get("verdict") != "PASS", failed=failed, stock_failed=stock, differs=info.get("differs"), report=R and dict(scope=R.get("scope"), package_verified=R.get("package_verified")))
if __name__ == "__main__":
    P = json.load(open("results_margin/orphan/a47_population.json")); jobs = [(os.path.basename(p.rstrip("/")), "S1", c) for p in P["relay6"] for c in CLASSES] + [(os.path.basename(p.rstrip("/")), "S0", c) for p in P["seqmem2"] for c in CLASSES]
    print("jobs", len(jobs), flush=True)
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, jobs))
    json.dump(res, open(OUT, "w"), indent=1); print("ok", len(res))
