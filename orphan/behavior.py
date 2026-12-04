"""Comparaison comportementale de paquets : empreinte canonique, diff, export DOT.

usage:
  python -m orphan.behavior fingerprint PAQUET
  python -m orphan.behavior diff PAQUET_A PAQUET_B
  python -m orphan.behavior dot PAQUET

Lit seulement controller.json ; ne touche pas au noyau gele et ne verifie PAS la signature
(utiliser `python -m orphan.cli verify` pour cela). Les observations sont alignees par VALEUR
(champ "obs" de controller.json), jamais par indice.
Codes de retour de diff : 0 equivalents, 1 differents, 2 alphabets incompatibles.
"""
import sys, json, hashlib, os
from collections import deque


def load(bundle):
    p = bundle if bundle.endswith(".json") else os.path.join(bundle, "controller.json")
    d = json.load(open(p))
    obs = [tuple(o) if isinstance(o, list) else o for o in d["obs"]]
    return dict(K=d["n_states"], cmd=d["cmd"], nxt=d["nxt"], obs=obs, s0=d["initial_state"],
                det={tuple(x) for x in d["determined"]})


def _by_value(c):
    """Reindexe les colonnes par ordre croissant de valeur d'observation."""
    order = sorted(range(len(c["obs"])), key=lambda i: json.dumps(c["obs"][i]))
    return order, [c["obs"][i] for i in order]


def canonical(c):
    """Automate de Mealy minimal, atteignable, relabellise par parcours en largeur, colonnes triees par valeur d'observation."""
    order, vals = _by_value(c)
    cmd = [[row[i] for i in order] for row in c["cmd"]]
    nxt = [[row[i] for i in order] for row in c["nxt"]]
    O = len(order); s0 = c["s0"]
    reach = {s0}; st = [s0]
    while st:
        s = st.pop()
        for o in range(O):
            t = nxt[s][o]
            if t not in reach: reach.add(t); st.append(t)
    R = sorted(reach); part = {s: 0 for s in R}
    while True:
        ids = {}; new = {}
        for s in R:
            key = (part[s], tuple(cmd[s]), tuple(part[nxt[s][o]] for o in range(O)))
            new[s] = ids.setdefault(key, len(ids))
        if len(set(new.values())) == len(set(part.values())): part = new; break
        part = new
    rep = {}
    for s in R: rep.setdefault(part[s], s)
    lab = {part[s0]: 0}; q = deque([rep[part[s0]]])
    while q:
        s = q.popleft()
        for o in range(O):
            b = part[nxt[s][o]]
            if b not in lab: lab[b] = len(lab); q.append(rep[b])
    table = sorted((lab[b], list(cmd[s]), [lab[part[nxt[s][o]]] for o in range(O)]) for b, s in rep.items())
    return dict(obs=vals, n_states=len(lab), table=[dict(state=a, cmd=b, nxt=c_) for a, b, c_ in table])


def fingerprint(c):
    can = canonical(c)
    h = hashlib.sha256(json.dumps(can, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return dict(fingerprint=h, minimal_states=can["n_states"], declared_states=c["K"], n_obs=len(can["obs"]), canonical=can)


def diff(a, b):
    """Equivalence de Mealy par parcours du produit. Alphabets alignes par valeur."""
    va = sorted(json.dumps(o) for o in a["obs"]); vb = sorted(json.dumps(o) for o in b["obs"])
    if va != vb:
        return dict(verdict="INCOMPATIBLE_ALPHABETS", only_in_a=sorted(set(va) - set(vb)), only_in_b=sorted(set(vb) - set(va)))
    ia = {json.dumps(o): i for i, o in enumerate(a["obs"])}; ib = {json.dumps(o): i for i, o in enumerate(b["obs"])}
    keys = sorted(ia)
    seen = {(a["s0"], b["s0"]): []}; q = deque([(a["s0"], b["s0"])]); undet = False
    while q:
        sa, sb = q.popleft(); path = seen[(sa, sb)]
        for k in keys:
            oa, ob = ia[k], ib[k]
            if (sa, oa) not in a["det"] or (sb, ob) not in b["det"]: undet = True
            ca, cb = a["cmd"][sa][oa], b["cmd"][sb][ob]
            if ca != cb:
                return dict(verdict="DIFFERENT", shortest_distinguishing_input=[json.loads(x) for x in path] + [json.loads(k)],
                            command_a=ca, command_b=cb, touches_undetermined_cells=undet)
            nxt = (a["nxt"][sa][oa], b["nxt"][sb][ob])
            if nxt not in seen: seen[nxt] = path + [k]; q.append(nxt)
    return dict(verdict="EQUIVALENT", product_states_explored=len(seen), touches_undetermined_cells=undet)


def dot(c):
    can = canonical(c); L = ["digraph behavior {", "  rankdir=LR;", "  node [shape=circle];", '  start [shape=point];', "  start -> 0;"]
    for r in can["table"]:
        for o, (cm, nx) in enumerate(zip(r["cmd"], r["nxt"])):
            L.append('  %d -> %d [label="%s / cmd %d"];' % (r["state"], nx, json.dumps(can["obs"][o]).replace('"', ""), cm))
    return "\n".join(L + ["}"])


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("fingerprint", "diff", "dot"): print(__doc__); sys.exit(64)
    if sys.argv[1] == "fingerprint": print(json.dumps(fingerprint(load(sys.argv[2])), indent=1))
    elif sys.argv[1] == "dot": print(dot(load(sys.argv[2])))
    else:
        r = diff(load(sys.argv[2]), load(sys.argv[3])); print(json.dumps(r, indent=1))
        sys.exit({"EQUIVALENT": 0, "DIFFERENT": 1}.get(r["verdict"], 2))
