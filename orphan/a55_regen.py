"""Addendum 55 : regenere et conserve les controleurs extraits depuis S1 (A52/A54). usage: python -m orphan.a55_regen SEED"""
import sys, json, dataclasses, os, multiprocessing as mp
from .backends.relay6_backend import GRUPolicy
from .backends.relay6_env import relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .verify.bundle import controller_to_json
from .scope import reach
CAP = 120
def run(S):
    ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
    rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
    el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
    a52 = {(x["inst"], x["theta"]): x for x in json.load(open(f"results_margin/orphan/a52_{S}_S1.json"))}
    def S1of(m): return [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]
    models = {i: extract_model(pol, dataclasses.replace(relay6_env(501 + i)[0], starts=S1of(relay6_env(501 + i)[1]))) for i in el}; TH = {"t0": theta_from_quantile(list(models.values()), 0.0), "q25": theta_from_quantile(list(models.values()), 0.25)}; ctx = mp.get_context("fork"); n = ok = 0
    for row in ref["rows"]:
        i = row["inst"]; env0, m = relay6_env(501 + i); U = [s for s in m.states if s[4] == 0]
        for key in ("t0", "q25"):
            if not a52[(i, key)]["computed"]: continue
            n += 1; Qu = ctx.Queue()
            def child(Qu=Qu, mod=models[i], th=TH[key]): Qu.put(minimal_controller(mod, th))
            pr = ctx.Process(target=child); pr.start(); pr.join(CAP)
            if pr.is_alive(): pr.kill(); pr.join(); continue
            cx, ctrl = Qu.get(timeout=30); cd = controller_to_json(ctrl); det = {tuple(x) for x in cd["determined"]}; M = set()
            for x in U:
                cells, unk = reach(cd, env0, [x])
                if not unk and not (cells - det): M.add(x)
            if sorted(map(list, M)) != a52[(i, key)]["M"]: continue
            d = f"results_margin/orphan/a55_s1x/b{S}_{i}_{key}"; os.makedirs(d, exist_ok=True); json.dump(cd, open(d + "/controller.json", "w")); ok += 1
    print("done", S, "attendus", n, "conservés (M identique à A52)", ok, flush=True)
if __name__ == "__main__": run(int(sys.argv[1]))
