"""Anonymous port-labelled graph search (non-geometric domain).  Instance = (n nodes, random connected graph with degrees 2..4, target node, node colours).
State (node, inport) with inport in {-1 (start), 0..deg-1}.  Action a in {0,1,2,3} takes port a mod deg.  Families: 'port' (deg, inport+1, here), 'bare' (deg, here), 'color' (deg, inport+1, colour, here).
GOAL = here (target node).  No BAD."""
import random, collections
from nexus_mealy import NexusMealyMachine
CMDS = [0, 1, 2, 3]; FAMILIES = ("port", "bare", "color", "cue")
def make_instance(seed, family):
    rng = random.Random(seed); n = rng.choice([12, 14, 16])
    while True:
        adj = {v: [] for v in range(n)}; order = list(range(n)); rng.shuffle(order)
        for i in range(1, n):
            u = order[i]; cand = [w for w in order[:i] if len(adj[w]) < 3]; w = rng.choice(cand); adj[u].append(w); adj[w].append(u)
        for _ in range(rng.choice([1, 2, 3, 4])):
            u, w = rng.sample(range(n), 2)
            if w not in adj[u] and len(adj[u]) < 3 and len(adj[w]) < 3: adj[u].append(w); adj[w].append(u)
        break
    for v in adj: rng.shuffle(adj[v])
    target = rng.randrange(n); col = [rng.randrange(3) for _ in range(n)]
    states = [(v, j, t) for v in range(n) for j in range(-1, len(adj[v])) for t in ((0, 1) if family == "cue" else (0,))]
    tmark = 1 if family == "cue" else 0
    dist0 = {target: 0}; dq0 = collections.deque([target])
    while dq0:
        a_ = dq0.popleft()
        for b_ in adj[a_]:
            if b_ not in dist0: dist0[b_] = dist0[a_] + 1; dq0.append(b_)
    hop = {v: (min(range(len(adj[v])), key=lambda p: dist0.get(adj[v][p], 99)) + 1 if v != target else 0) for v in range(n)}
    def delta(s, a):
        v, j, t = s
        if v == target: return s
        w = adj[v][a % len(adj[v])]; return (w, adj[w].index(v), tmark)
    def out(s):
        v, j, t = s; here = int(v == target); d = len(adj[v])
        if family == "cue": return (d, hop[v] if t == 0 else 0, here)
        if family == "port": return (d, j + 1, here)
        if family == "bare": return (d, here)
        return (d, j + 1, col[v], here)
    m = NexusMealyMachine(states, CMDS, delta, out); m.family = family; m.adj = adj; m.target = target; m.col = col
    m.starts = [s for s in states if s[0] != target and (family != 'cue' or (s[1] == -1 and s[2] == 0))]; return m
GOAL = lambda o: o[-1] == 1
BAD = lambda o: False
def featurize(o, family):
    f = [0.0] * 4; f[o[0] - 1] = 1.0
    if family == "bare": return f + [float(o[-1])]
    if family == "cue":
        c = [0.0] * 4; c[o[1]] = 1.0; return f + c + [float(o[-1])]
    ip = [0.0] * 5; ip[o[1]] = 1.0
    if family == "port": return f + ip + [float(o[-1])]
    cl = [0.0] * 3; cl[o[2]] = 1.0; return f + ip + cl + [float(o[-1])]
def teacher(m):
    adj = m.adj; dist = {m.target: 0}; dq = collections.deque([m.target])
    while dq:
        v = dq.popleft()
        for w in adj[v]:
            if w not in dist: dist[w] = dist[v] + 1; dq.append(w)
    best = {}
    for s in m.states:
        v = s[0]
        if v == m.target: continue
        best[s] = min(range(len(adj[v])), key=lambda p: dist.get(adj[v][p], 99))
    d = {s: dist.get(s[0], 99) for s in m.states}; return d, best
