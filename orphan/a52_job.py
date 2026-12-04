"""Addendum 52. usage: python -m orphan.a52_job SEED DE (DE = S0|S1) -> results_margin/orphan/a52_{SEED}_{DE}.json"""
import sys, json, signal, dataclasses, time
from .backends.relay6_backend import GRUPolicy
from .backends.relay6_env import relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller, theta_from_quantile
from .verify.bundle import controller_to_json
from .scope import reach
CAP = 120
import os; HARD = os.environ.get('A52_HARD') == '1'
class TO(Exception): pass
def _h(*a): raise TO()
def run(S, DE):
    ref = json.load(open(f"results_margin/rl18/margin22_{S}.json")); npz = f"results_margin/rl18/gru_{S}.npz"; pol = GRUPolicy(npz)
    rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
    el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
    def env_for(i):
        env, m = relay6_env(501 + i)
        if DE == "S1": env = dataclasses.replace(env, starts=[(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)])
        return env, m
    models = {i: extract_model(pol, env_for(i)[0]) for i in el}; TH = {q: theta_from_quantile(list(models.values()), q) for q in (0.0, 0.25)}; out = []
    signal.signal(signal.SIGALRM, _h)
    for row in ref["rows"]:
        i = row["inst"]; env0, m = relay6_env(501 + i); U = [s for s in m.states if s[4] == 0]; S1 = {(0, c, w, la, 0) for c in range(m.C) for w in range(m.R + 1) for la in range(m.C + 1)}
        # succes du GRU sur les departs S1
        ok = 0
        for s in S1:
            h = pol.initial(); x = s
            for _ in range(80):
                o = env0.out(x)
                if env0.is_bad(o): break
                if env0.is_goal(o): ok += 1; break
                c, h, _lg = pol.step(h, o); x = env0.delta(x, c)
        for key, q in (("t0", 0.0), ("q25", 0.25)):
            rec = dict(S=S, inst=i, theta=key, DE=DE, gru_succ_S1=ok / len(S1), nU=len(U), nH=len([u for u in U if u not in S1]))
            t0 = time.time()
            if HARD:
                import multiprocessing as mp; ctx = mp.get_context("fork"); Q = ctx.Queue()
                def child(Q=Q, mod=models[i], th=TH[q]): Q.put(minimal_controller(mod, th))
                pr = ctx.Process(target=child); pr.start(); pr.join(CAP)
                if pr.is_alive(): pr.kill(); pr.join(); rec["computed"] = False; out.append(rec); continue
                cx, ctrl = Q.get(timeout=30)
            else:
                signal.alarm(CAP)
                try: cx, ctrl = minimal_controller(models[i], TH[q]); signal.alarm(0)
                except TO: rec["computed"] = False; out.append(rec); continue
            rec["computed"] = True; rec["secs"] = round(time.time() - t0, 1); cd = controller_to_json(ctrl); det = {tuple(x) for x in cd["determined"]}; env = env0
            M = set(); cause = dict(unk=0, und=0, both=0)
            for x in U:
                cells, unk = reach(cd, env, [x]); und = bool(cells - det)
                if not unk and not und: M.add(x)
                elif x not in S1: cause["unk" if unk and not und else "und" if und and not unk else "both"] += 1
            H = [u for u in U if u not in S1]; rec.update(K=cd["n_states"], ndet=len(det), nM=len(M), covH=len([h for h in H if h in M]) / len(H), S1_in_M=all(s in M for s in S1), cause_H=cause, M=[list(x) for x in sorted(M)])
            if DE == "S0":
                try: rec["repro"] = json.load(open(f"results_margin/orphan/bundles/b{S}_{i}_{key}/controller.json")) == json.loads(json.dumps(cd))
                except Exception as e: rec["repro"] = None
            out.append(rec)
    json.dump(out, open(f"results_margin/orphan/a52_{S}_{DE}.json", "w")); print("done", S, DE, len(out), flush=True)
if __name__ == "__main__": run(int(sys.argv[1]), sys.argv[2])
