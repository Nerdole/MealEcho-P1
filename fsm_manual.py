"""Manual FSM (spec: fsm_manual_spec.md) evaluated on fixed lots A/B of the cue task. usage: python fsm_manual.py"""
import sys; sys.argv = [sys.argv[0], "0"]
exec(open("multimap_eval_cue.py").read().split("def _solve_k")[0])
import json
def nearest_turn(rel, d):
    k = (d - rel) % 4; return ("GAUCHE", (rel - 1) % 4) if k == 3 else ("DROITE", (rel + 1) % 4)
def fsm(state, o):
    f, l, r = o[0], o[1], o[2]
    if state is None: plan = (o[5], o[6]); rel = 0; dt = 0
    else: rel, plan, dt = state
    D = set(); fw, rg = plan
    if fw == 1: D.add(0)
    if fw == -1: D.add(2)
    if rg == 1: D.add(1)
    if rg == -1: D.add(3)
    if dt > 0 and not f: return "AVANCER", (rel, plan, dt - 1)
    if not D:
        if not f: return "AVANCER", (rel, plan, 0)
        return "DROITE", ((rel + 1) % 4, plan, 0)
    if rel in D:
        if not f: return "AVANCER", (rel, plan, 0)
        others = [d for d in D if d != rel]
        if others: c, nr = nearest_turn(rel, others[0]); return c, (nr, plan, 0)
        if not r: return "DROITE", ((rel + 1) % 4, plan, 2)
        if not l: return "GAUCHE", ((rel - 1) % 4, plan, 2)
        return "DROITE", ((rel + 1) % 4, plan, 0)
    d = min(D, key=lambda d: min((d - rel) % 4, (rel - d) % 4)); c, nr = nearest_turn(rel, d); return c, (nr, plan, 0)
def run(m, S, T=400):
    reached = crashed = 0; used = set()
    for s in S:
        st = None; x = s
        for _ in range(T + 1):
            o = m.out(x)
            if BAD(o): crashed += 1; break
            if GOAL(o): reached += 1; break
            used.add((st if st is None else st, o)); c, st = fsm(st, o); x = m.delta(x, c)
    return reached, crashed, len(S), used
res = {}; allused = set()
for n, maps in SETS.items():
    R = C = N = 0
    for m, S in maps:
        r, c, k, u = run(m, S); R += r; C += c; N += k; allused |= u
    res[n] = dict(reached=R, crashed=C, starts=N, rate=R / N); print(n, res[n])
states = {u[0] for u in allused if u[0] is not None}; res["states_reached"] = len(states) + 1; res["pairs_used"] = len(allused)
print("states reached (incl. INIT)", res["states_reached"], "distinct (state,obs) pairs", res["pairs_used"])
json.dump(res, open("results_margin/fsm_manual.json", "w"))
