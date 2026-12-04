"""Addendum 53 : dose-reponse de la largeur d'extraction (q25 seul). usage: python -m orphan.a53_job SEED -> results_margin/orphan/a53_{SEED}.json"""
import sys, json, dataclasses, time, random, multiprocessing as mp
from .backends.relay6_backend import GRUPolicy
from .backends.relay6_env import relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .verify.bundle import controller_to_json
from .scope import reach
CAP = 120; CONF = [("f0", 0.0), ("f25", 0.25), ("f50", 0.5), ("f100", 1.0), ("C", None)]
def domains(S, i, m, env0):
    S1 = [(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)]; S0 = list(env0.starts); rest = [s for s in S1 if s not in set(S0)]
    rng = random.Random(f"a53-{S}-{i}"); order = rest[:]; rng.shuffle(order); U = [s for s in m.states if s[4] == 0]; out = [s for s in U if s not in set(S1)]
    rc = random.Random(f"a53C-{S}-{i}").sample(out, len(rest)); D = {}
    for k, f in CONF:
        if k == "f100": D[k] = S1                                     # meme liste que A52 (reproduction)
        elif k == "C": D[k] = S0 + rc
        else: D[k] = S0 + order[:round(f * len(order))]
    return D, set(S1), U, set(rc)
def run(S):
    ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); pol = GRUPolicy(f"results_margin/rl18/gru_{S}.npz")
    rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
    el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]; DD = {}
    for i in el: env0, m = relay6_env(501 + i); DD[i] = domains(S, i, m, env0)
    out = []; ctx = mp.get_context("fork")
    for k, _ in CONF:
        models = {i: extract_model(pol, dataclasses.replace(relay6_env(501 + i)[0], starts=DD[i][0][k])) for i in el}; TH = theta_from_quantile(list(models.values()), 0.25)
        for row in ref["rows"]:
            i = row["inst"]; env0, m = relay6_env(501 + i); D, S1, U, RC = DD[i]; rec = dict(S=S, inst=i, theta="q25", conf=k, nD=len(D[k]))
            Q = ctx.Queue()
            def child(Q=Q, mod=models[i]): Q.put(minimal_controller(mod, TH))
            pr = ctx.Process(target=child); pr.start(); pr.join(CAP)
            if pr.is_alive(): pr.kill(); pr.join(); rec["computed"] = False; out.append(rec); continue
            cx, ctrl = Q.get(timeout=30); cd = controller_to_json(ctrl); det = {tuple(x) for x in cd["determined"]}; M = set()
            for x in U:
                cells, unk = reach(cd, env0, [x])
                if not unk and not (cells - det): M.add(x)
            H = [u for u in U if u not in S1]; HC = [h for h in H if h not in RC]; seen = [s for s in S1 if s not in set(D[k])]
            rec.update(computed=True, K=cd["n_states"], ndet=len(det), c_H=len([h for h in H if h in M]) / len(H), c_HC=len([h for h in HC if h in M]) / len(HC), c_seen=(len([s for s in seen if s in M]) / len(seen)) if seen else None, M=[list(x) for x in sorted(M)])
            out.append(rec)
    json.dump(out, open(f"results_margin/orphan/a53_{S}.json", "w")); print("done", S, len(out), flush=True)
if __name__ == "__main__": run(int(sys.argv[1]))
