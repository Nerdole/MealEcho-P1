"""Relay-corridor domain.  Instance = (C doors in {2,3,4}, corridor length L in 3..8, tolerated wrong tries R in 0..C-1).
A cue c in 0..C-1 is visible only at position 0.  Command 0 advances one cell (positions 0..L, junction = L+1); other commands in the corridor wait.
At the junction command a in 1..C opens door a: a-1==cue -> GOAL; else wrong count w+=1, BAD if w>R, else back at the junction with last=a (visible).
Observation = (pos, cue_visible+1 or 0, last, flag) with flag 0 normal / 1 goal / 2 dead.  Memory needed for a policy that always wins = ceil(C/(R+1)) cue classes."""
import random, collections
from nexus_mealy import NexusMealyMachine
CMDS = [0, 1, 2, 3, 4]
def make_instance(seed, family="relay"):
    rng = random.Random(seed); C = rng.choice([2, 3, 4]); L = rng.choice([3, 4, 5, 6, 7, 8]); R = rng.randrange(C)
    return build(C, L, R)
def build(C, L, R):
    J = L + 1; m_C = [C]; m_R = [R]
    states = [(p, c, w, la, f) for p in range(J + 1) for c in range(C) for w in range(R + 1) for la in range(C + 1) for f in (0, 1, 2)]
    def delta(s, u):
        p, c, w, la, f = s
        if f: return s
        if p < J: return (p + 1, c, w, la, 0) if u == 0 else s
        if u == 0 or u > C: return s
        if u - 1 == c: return (p, c, w, u, 1)
        return (p, c, R, u, 2) if w + 1 > R else (p, c, w + 1, u, 0)
    def out(s):
        p, c, w, la, f = s
        return (p, (c + 1) if p == 0 else 0, la, m_C[0], m_R[0], int(p == J), f)
    m = NexusMealyMachine(states, CMDS, delta, out); m.C, m.L, m.R = C, L, R; m.family = "relay"; m.need = -(-C // (R + 1))
    m.starts = [(0, c, 0, 0, 0) for c in range(C)]; return m
GOAL = lambda o: o[-1] == 1
BAD = lambda o: o[-1] == 2
def featurize(o):
    f = [0.0] * 10; f[o[0]] = 1.0; c = [0.0] * 5; c[o[1]] = 1.0; la = [0.0] * 5; la[o[2]] = 1.0; cc = [0.0] * 5; cc[o[3]] = 1.0; rr = [0.0] * 4; rr[o[4]] = 1.0; return f + c + la + cc + rr + [float(o[5]), float(o[6] == 1)]
def teacher(m):
    """BFS shortest path over reachable states; returns (dist, best command)."""
    reach = set(m.starts); dq = collections.deque(m.starts)
    while dq:
        s = dq.popleft()
        if BAD(m.out(s)) or GOAL(m.out(s)): continue
        for u in CMDS:
            s2 = m.delta(s, u)
            if s2 not in reach: reach.add(s2); dq.append(s2)
    INF = 10 ** 9; dist = {s: (0 if GOAL(m.out(s)) else INF) for s in reach}; best = {}; ch = True
    while ch:
        ch = False
        for s in reach:
            if GOAL(m.out(s)) or BAD(m.out(s)): continue
            for u in CMDS:
                d2 = dist.get(m.delta(s, u), INF) + 1
                if d2 < dist[s]: dist[s] = d2; best[s] = u; ch = True
    return dist, best
