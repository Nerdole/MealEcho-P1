"""Observable-information teacher: belief B = states of the instance consistent with observation history; action = majority of omniscient best port over B (ties -> smallest)."""
import collections
from graphx import teacher, GOAL, BAD
def belief_teacher_run(m, s0, act=None, T=60, tdata=None):
    """Roll out from true start s0. act(o_hist)->cmd if given (DAgger-style, learner acts), else follow belief majority. Returns (obs list, labels list, success)."""
    dist, best = tdata if tdata is not None else teacher(m)
    o = m.out(s0); B = set(st for st in m.starts if m.out(st) == o); x = s0; obs = []; ys = []
    for _ in range(T):
        if BAD(o): return obs, ys, False
        if GOAL(o): return obs, ys, True
        cnt = collections.Counter(best[b] % 4 for b in B if b in best)
        lab = min(cnt, key=lambda a: (-cnt[a], a)); obs.append(o); ys.append(lab)
        a = lab if act is None else act(o)
        x = m.delta(x, a); o = m.out(x); B = set(m.delta(b, a) for b in B); B = set(b for b in B if m.out(b) == o)
    return obs, ys, GOAL(o)
