"""Ecriture / lecture d'un paquet (bundle) controleur + certificat."""
import json, os, hashlib, subprocess, sys
from ..core.controller import CompiledController
from ..compilation.c import generate_c
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()
def controller_to_json(ctrl):
    obs = [None] * len(ctrl.obs_ids)
    for o, i in ctrl.obs_ids.items(): obs[i] = list(o)
    N, O = ctrl.n_states, len(ctrl.obs_ids)
    return dict(n_states=N, initial_state=ctrl.initial_state, assign=list(ctrl.assign), obs=obs, cmd=[[ctrl.cmd[(k, o)] for o in range(O)] for k in range(N)], nxt=[[ctrl.nxt[(k, o)] for o in range(O)] for k in range(N)], determined=sorted([list(x) for x in ctrl.determined]))
def controller_from_json(d):
    N = d["n_states"]; O = len(d["obs"]); obs_ids = {tuple(o): i for i, o in enumerate(d["obs"])}
    return CompiledController(assign=d["assign"], cmd={(k, o): d["cmd"][k][o] for k in range(N) for o in range(O)}, nxt={(k, o): d["nxt"][k][o] for k in range(N) for o in range(O)}, determined=frozenset(tuple(x) for x in d["determined"]), obs_ids=obs_ids, n_states=N)
def write_bundle(path, name, ctrl, model, Es, env_seed, claims, policy_file=None, env_spec=None):
    os.makedirs(path, exist_ok=True)
    json.dump(controller_to_json(ctrl), open(f"{path}/controller.json", "w"), sort_keys=True)
    json.dump(dict(n_hidden=model.n_hidden, edges=[[n, o, list(A), n2] for (n, o, A, n2) in Es]), open(f"{path}/edges.json", "w"), sort_keys=True)
    open(f"{path}/controller.c", "w").write(generate_c(ctrl, name))
    cert = dict(name=name, env=env_spec or dict(backend="relay6", seed=env_seed), claims=claims, files={f: sha(f"{path}/{f}") for f in ("controller.json", "edges.json", "controller.c")},
                provenance=dict(policy_weights_sha256=sha(policy_file) if policy_file else None, note="non verifiable depuis le paquet"))
    json.dump(cert, open(f"{path}/certificate.json", "w"), sort_keys=True, indent=1)
