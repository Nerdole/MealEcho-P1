"""Simulateur par lots du GRU sur seqmem2 (Addendum 37). Environnement reimplemente : succes apres N pas corrects, echec a la premiere commande contrainte != req."""
import numpy as np
from seqmem2 import TASKS
sg = lambda a: 1 / (1 + np.exp(-a))
def req_matrix(task, S):
    """S : (B,N) entiers 0/1 -> (B,N) ; -1 = pas libre."""
    B, N = S.shape; R = -np.ones((B, N), dtype=np.int64)
    if task == "first": R[:, 1:] = S[:, [0]]
    elif task == "echo3": R[:, 3:] = S[:, :-3]
    elif task == "parity": R[:] = np.cumsum(S, axis=1) % 2
    else: raise ValueError(task)
    return R
def gru_batch(P, task, S, G=16):
    B, N = S.shape; tid = TASKS.index(task); R = req_matrix(task, S); h = np.zeros((B, 16)); alive = np.ones(B, bool)
    CMD = np.zeros((B, N), dtype=np.int64); MAR = np.zeros((B, N)); ALIVE = np.zeros((B, N), bool); ERR = np.zeros((B, N), bool)
    for t in range(N):
        x = np.zeros((B, 5)); x[:, tid] = 1.0; x[:, 3] = S[:, t]
        z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"]); n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h
        lg = h2 @ P["Wo"] + P["bo"]; c = np.argmax(lg, axis=1); h = np.round(h2 * G) / G
        CMD[:, t] = c; MAR[:, t] = np.abs(lg[:, 0] - lg[:, 1]); ALIVE[:, t] = alive; e = alive & (R[:, t] >= 0) & (c != R[:, t]); ERR[:, t] = e; alive = alive & ~e
    return dict(cmd=CMD, mar=MAR, alive=ALIVE, err=ERR, req=R, success=alive)
def ctrl_batch(c, task, S):
    """Controleur direct (table) : -> (succes (B,), touche (B,)). c : orphan.audit.transfer.Ctrl."""
    B, N = S.shape; tid = TASKS.index(task); R = req_matrix(task, S); ok = np.ones(B, bool); touched = np.zeros(B, bool); k = np.full(B, c.k0, dtype=np.int64)
    oi = {b: c.obs.get((tid, b, 0)) for b in (0, 1)}; cmdT = np.array(c.cmd); nxtT = np.array(c.nxt)
    for t in range(N):
        bits = S[:, t]; u = np.zeros(B, dtype=np.int64); k2 = k.copy()
        for b in (0, 1):
            m = bits == b
            if oi[b] is None: touched |= m; continue
            idx = oi[b]; u[m] = cmdT[k[m], idx]; k2[m] = nxtT[k[m], idx]; touched[m] |= np.array([(int(kk), idx) not in c.det for kk in k[m]]) if m.any() else False
        ok &= ~((R[:, t] >= 0) & (u != R[:, t])); k = k2
    return ok, touched
