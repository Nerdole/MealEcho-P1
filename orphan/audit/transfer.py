"""Audit du transfert comportemental (Addendum 36). Reference = execution directe du GRU ; aucun import de l'extracteur ni des aretes."""
import json, os, numpy as np
from seqmem2 import build, req, GOAL, BAD, featurize, streams, split, instances, CMDS
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sg = lambda a: 1 / (1 + np.exp(-a))
class GRU:
    def __init__(self, seed, H=16, G=16): self.P = dict(np.load(f"{ROOT}/results_margin/seq2/gru_{seed}.npz")); self.H = H; self.G = G
    def step(self, h, o):
        P = self.P; x = np.array(featurize(o), dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
        n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h; lg = h2 @ P["Wo"] + P["bo"]
        return int(np.argmax(lg)), np.round(h2 * self.G) / self.G, lg
def gru_rollout(g, m, s0, cap):
    h = np.zeros(g.H); x = s0; cmds = []; mar = []; obs = []
    for _ in range(cap):
        o = m.out(x)
        if BAD(o): return dict(succ=False, cmds=cmds, mar=mar, obs=obs)
        if GOAL(o): return dict(succ=True, cmds=cmds, mar=mar, obs=obs)
        c, h, lg = g.step(h, o); cmds.append(c); mar.append(float(abs(lg[0] - lg[1]))); obs.append(o); x = m.delta(x, c)
    return dict(succ=False, cmds=cmds, mar=mar, obs=obs)
class Ctrl:
    def __init__(self, bundle):
        cd = json.load(open(f"{bundle}/controller.json")); self.cmd = cd["cmd"]; self.nxt = cd["nxt"]; self.obs = {tuple(o): i for i, o in enumerate(cd["obs"])}; self.det = {tuple(x) for x in cd["determined"]}; self.K = cd["n_states"]; self.k0 = cd["initial_state"]
def ctrl_rollout(c, m, s0, cap):
    k = c.k0; x = s0; cmds = []; touched = False
    for _ in range(cap):
        o = m.out(x)
        if BAD(o): return dict(succ=False, cmds=cmds, touched=touched)
        if GOAL(o): return dict(succ=True, cmds=cmds, touched=touched)
        if o not in c.obs: touched = True; u = 0
        else:
            oi = c.obs[o]
            if (k, oi) not in c.det: touched = True
            u = c.cmd[k][oi]; k = c.nxt[k][oi]
        cmds.append(u); x = m.delta(x, u)
    return dict(succ=False, cmds=cmds, touched=touched)
def compare(task, s0, gr, cr):
    """accord sur le prefixe aligne (les observations ne dependent pas des actions : memes bits tant qu'aucun des deux n'echoue)."""
    n = min(len(gr["cmds"]), len(cr["cmds"])); first_any = first_req = None
    for t in range(n):
        if gr["cmds"][t] != cr["cmds"][t]:
            if first_any is None: first_any = t
            if first_req is None and req(task, s0, t) is not None: first_req = t
    return first_any, first_req
def run_pair(g, c, task, N, starts, cap=None):
    """-> liste d'enregistrements par flux."""
    m = build(task, N, starts); cap = cap or N + 3; rows = []
    for s0 in m.starts:
        gr = gru_rollout(g, m, s0, cap); cr = ctrl_rollout(c, m, s0, cap); fa, fr = compare(task, s0[0], gr, cr)
        rows.append(dict(gsucc=gr["succ"], csucc=cr["succ"], touched=cr["touched"], first_any=fa, first_req=fr, minmar=min(gr["mar"]) if gr["mar"] else None, mar_at_dis=(gr["mar"][fa] if fa is not None and fa < len(gr["mar"]) else None), N=N))
    return rows
def gru_only(g, task, N, starts, cap=None):
    m = build(task, N, starts); cap = cap or N + 3; return [gru_rollout(g, m, s0, cap) for s0 in m.starts]
