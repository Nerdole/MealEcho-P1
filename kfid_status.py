"""Extracteur exact K_fid avec statuts explicites (Addendum 20). Plus de valeur sentinelle.
extract_kfid(E, nh, no, nc, kmax, timeout) -> dict(status, value, lower_bound, last_unsat_K, last_tested_K, reason, search_limit, certificate)
 status: EXACT (SAT a K, UNSAT a K-1, automate verifie sur E) | CENSORED (borne inferieure seulement)
 reason (si CENSORED): TIMEOUT | SEARCH_LIMIT.  Aucune valeur n'est jamais renvoyee dans 'value' si le statut n'est pas EXACT."""
import threading
from pysat.solvers import Glucose4
def _solve(E, nh, no, nc, K, timeout):
    nv = [0]
    def new(): nv[0] += 1; return nv[0]
    x = [[new() for _ in range(K)] for _ in range(nh)]; cm = [[[new() for _ in range(nc)] for _ in range(no)] for _ in range(K)]; nx = [[[new() for _ in range(K)] for _ in range(no)] for _ in range(K)]
    s = Glucose4(); add = s.add_clause
    def eo(v):
        add(v); [add([-v[a], -v[b]]) for a in range(len(v)) for b in range(a + 1, len(v))]
    for n in range(nh): eo(x[n])
    for k in range(K):
        for o in range(no): eo(cm[k][o]); eo(nx[k][o])
    add([x[0][0]])
    for (n, o, c, n2) in E:
        A = (c,) if isinstance(c, int) else tuple(c)
        for k in range(K):
            add([-x[n][k]] + [cm[k][o][a] for a in A])
            for k2 in range(K): add([-x[n][k], -nx[k][o][k2], x[n2][k2]])
    timer = threading.Timer(timeout, lambda: s.interrupt()); timer.start(); r = s.solve_limited(expect_interrupt=True); timer.cancel()
    mach = None
    if r:
        mdl = set(l for l in s.get_model() if l > 0)
        assign = [next(k for k in range(K) if x[n][k] in mdl) for n in range(nh)]
        cmd = {(k, o): next(c for c in range(nc) if cm[k][o][c] in mdl) for k in range(K) for o in range(no)}
        nxt = {(k, o): next(k2 for k2 in range(K) if nx[k][o][k2] in mdl) for k in range(K) for o in range(no)}
        mach = (assign, cmd, nxt)
    s.delete(); return r, mach
def verify(E, mach):
    assign, cmd, nxt = mach
    return all(cmd[(assign[n], o)] in ((c,) if isinstance(c, int) else tuple(c)) and nxt[(assign[n], o)] == assign[n2] for (n, o, c, n2) in E)
def extract_kfid(E, nh, no, nc, kmax=20, timeout=300):
    kmax = min(kmax, nh); last_unsat = 0; res = dict(search_limit=kmax, timeout=timeout)
    for K in range(1, kmax + 1):
        r, mach = _solve(E, nh, no, nc, K, timeout)
        if r is None: return dict(res, status="CENSORED", reason="TIMEOUT", value=None, lower_bound=last_unsat + 1, last_unsat_K=last_unsat, last_tested_K=K, certificate=None)
        if r:
            ok = verify(E, mach)
            return dict(res, status="EXACT" if ok else "CENSORED", reason=None if ok else "CERTIFICATE_FAILED", value=K if ok else None, lower_bound=K if ok else last_unsat + 1, last_unsat_K=last_unsat, last_tested_K=K, certificate="verified" if ok else "failed", machine=mach if ok else None)
        last_unsat = K
    return dict(res, status="CENSORED", reason="SEARCH_LIMIT", value=None, lower_bound=last_unsat + 1, last_unsat_K=last_unsat, last_tested_K=kmax, certificate=None)
