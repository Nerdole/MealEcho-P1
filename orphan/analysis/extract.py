import numpy as np
from ..core.behavioral_model import BehavioralModel
def extract_model(policy, env, max_steps=200):
    """Trajectoires de la politique depuis tous les departs ; etat cache -> noeud ; toute arete observee est gardee."""
    h0 = policy.initial(); hid = {tuple(h0): 0}; oid = {}; E = {}
    def hx(h):
        k = tuple(h)
        if k not in hid: hid[k] = len(hid)
        return hid[k]
    for s in env.starts:
        h = policy.initial(); x = s
        for _ in range(max_steps):
            o = env.out(x)
            if env.is_bad(o) or env.is_goal(o): break
            c, h2, lg = policy.step(h, o); E[(hx(h), oid.setdefault(o, len(oid)), c, hx(h2))] = lg; h = h2; x = env.delta(x, c)
    return BehavioralModel(edges=E, n_hidden=len(hid), obs_ids=oid, n_commands=env.n_commands, scope=dict(n_edges=len(E), n_hidden=len(hid), env=env.name))
