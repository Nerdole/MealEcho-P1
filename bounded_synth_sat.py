"""Exact controller synthesis with a step budget, by SAT on the unrolled runs.
K_H(m, starts) = least K such that some K-memory controller (m0 = 0, table (mem, y) -> (cmd, mem')) takes EVERY start to GOAL within H steps
without BAD.  H is part of the claim: UNSAT at (K, H) proves 'no K-controller reaches the goal from all starts within H steps'.
For H >= |X| * K it is the unbounded statement (a K-controller never repeats (x, mem)).  Runs are free (commands are variables), so no
enumeration of runs: variables p[s,t,q] (run of start s is at state q at time t), c[s,t,u], m[s,t,k], and the table cmd[k,y,u], nxt[k,y,k']."""
from pysat.solvers import Cadical153



def solve_bounded(m, starts, K, H, is_goal, is_bad, timeout=None):
    """Returns table {(k, y): (cmd, k')} (a witness) or False (UNSAT) or None (resource limit)."""
    U = list(m.inputs); term = {}
    def T(q):
        if q not in term: term[q] = is_goal(m.out(q))
        return term[q]
    nx = lambda q, u: q if T(q) else m.delta(q, u)
    nv = [0]
    def new(): nv[0] += 1; return nv[0]
    s_ = Cadical153(); add = s_.add_clause
    outs = {}
    def Y(q):
        if q not in outs: outs[q] = m.out(q)
        return outs[q]
    layers = []
    for s in starts:
        L = [{s}]
        for t in range(H):
            nxt = set()
            for q in L[-1]:
                if is_bad(Y(q)): continue
                if T(q): nxt.add(q)
                else: nxt.update(m.delta(q, u) for u in U)
            L.append(nxt)
        layers.append(L)
    ys = sorted({Y(q) for L in layers for lay in L for q in lay}, key=repr)
    CMD = {(k, y, u): new() for k in range(K) for y in ys for u in U}
    NXT = {(k, y, k2): new() for k in range(K) for y in ys for k2 in range(K)}
    for k in range(K):
        for y in ys:
            add([CMD[k, y, u] for u in U]); add([NXT[k, y, k2] for k2 in range(K)])
            for i in range(len(U)):
                for j in range(i): add([-CMD[k, y, U[i]], -CMD[k, y, U[j]]])
            for i in range(K):
                for j in range(i): add([-NXT[k, y, i], -NXT[k, y, j]])
    for si, s in enumerate(starts):
        L = layers[si]
        P = {(t, q): new() for t in range(H + 1) for q in L[t]}
        M_ = {(t, k): new() for t in range(H + 1) for k in range(K)}
        add([P[0, s]]); add([M_[0, 0]])
        for t in range(H + 1):
            add([P[t, q] for q in L[t]])
            qs = sorted(L[t], key=repr)
            for i in range(len(qs)):
                for j in range(i): add([-P[t, qs[i]], -P[t, qs[j]]])
            add([M_[t, k] for k in range(K)])
            for i in range(K):
                for j in range(i): add([-M_[t, i], -M_[t, j]])
        for q in L[H]:
            if not T(q): add([-P[H, q]])                          # must have reached the goal by H
        for t in range(H + 1):
            for q in L[t]:
                if is_bad(Y(q)): add([-P[t, q]])
        for t in range(H):
            for q in L[t]:
                if is_bad(Y(q)): continue
                if T(q): add([-P[t, q], P[t + 1, q]]); continue
                y = Y(q)
                for u in U:
                    q2 = nx(q, u)
                    for k in range(K):
                        # at q with memory k: the table decides command u and next memory k2; the run goes to delta(q, u)
                        add([-P[t, q], -M_[t, k], -CMD[k, y, u], P[t + 1, q2]])
                        for k2 in range(K): add([-P[t, q], -M_[t, k], -CMD[k, y, u], -NXT[k, y, k2], M_[t + 1, k2]])
    if timeout:
        import threading
        timer = threading.Timer(timeout, lambda: s_.interrupt()); timer.start()
        ok = s_.solve_limited(expect_interrupt=True); timer.cancel()
    else: ok = s_.solve()
    if ok is None: return None
    if not ok: return False
    mod = set(l for l in s_.get_model() if l > 0)
    tab = {}
    for (k, y, u), v in CMD.items():
        if v in mod:
            k2 = next(k2 for k2 in range(K) if NXT[k, y, k2] in mod); tab[(k, y)] = (u, k2)
    return tab


def replay(m, starts, tab, H, is_goal, is_bad):
    """Independent check of a witness table: every start reaches GOAL within H steps without BAD (undefined cell = failure)."""
    for s in starts:
        x, mem = s, 0
        for _ in range(H + 1):
            o = m.out(x)
            if is_bad(o): return False
            if is_goal(o): break
            if (mem, o) not in tab: return False
            u, mem = tab[(mem, o)]; x = m.delta(x, u)
        else: return False
    return True


def k_bounded(m, starts, H, Kmax, is_goal, is_bad, timeout=None):
    """(K, table) for the least K <= Kmax, (inf, None) if every K <= Kmax is UNSAT, (None, None) if a limit was hit first."""
    undecided = False
    for K in range(1, Kmax + 1):
        r = solve_bounded(m, starts, K, H, is_goal, is_bad, timeout)
        if r is None: undecided = True; continue
        if r is not False:
            assert replay(m, starts, r, H, is_goal, is_bad), "witness table failed replay"
            return K, r
    return (None, None) if undecided else (float("inf"), None)
