"""Sequence-memory domain (independent of relay).  Instance = (task, N).  A bit stream s in {0,1}^N is revealed one bit per step (observation = task id, current bit, flag).
The command u in {0,1} at time t must equal req(task, s, t) (None = free), else BAD; reaching t=N-1 correctly = GOAL.
Tasks and their minimal automaton sizes (by definition): echo1:2, echo2:4, echo3:8 (output the bit seen k steps ago), parity:2 (parity of bits so far), cnt3:3, cnt4:4, cnt5:5 (1 iff number of ones so far is 0 mod m)."""
import random
from nexus_mealy import NexusMealyMachine
TASKS = ["echo1", "echo2", "echo3", "parity", "cnt3", "cnt4", "cnt5"]; MIN_STATES = dict(echo1=2, echo2=4, echo3=8, parity=2, cnt3=3, cnt4=4, cnt5=5)
CMDS = [0, 1]
def req(task, s, t):
    if task.startswith("echo"): k = int(task[4:]); return s[t - k] if t >= k else None
    if task == "parity": return sum(s[:t + 1]) % 2
    m = int(task[3:]); return 1 if sum(s[:t + 1]) % m == 0 else 0
def streams(N, n, seed, exclude=()):
    rng = random.Random(seed); ex = set(exclude); out = []
    while len(out) < n:
        s = tuple(rng.randrange(2) for _ in range(N))
        if s not in ex and s not in out: out.append(s)
    return out
def split(task, N, idx):
    """disjoint train / crit / test stream sets for instance idx (fixed seeds)."""
    te = streams(N, 64, 50000 + idx); cr = streams(N, 64, 60000 + idx, te); tr = streams(N, 128, 70000 + idx, te + cr); return tr, cr, te
def build(task, N, starts_streams):
    tid = TASKS.index(task)
    def delta(st, u):
        s, t, f = st
        if f: return st
        r = req(task, s, t)
        if r is not None and u != r: return (s, t, 2)
        return (s, t, 1) if t == N - 1 else (s, t + 1, 0)
    def out(st):
        s, t, f = st; return (tid, 0 if f else s[t], f)
    starts = [(s, 0, 0) for s in starts_streams]; seen = set(starts); fr = list(starts)
    while fr:
        x = fr.pop()
        for u in CMDS:
            y = delta(x, u)
            if y not in seen: seen.add(y); fr.append(y)
    m = NexusMealyMachine(sorted(seen), CMDS, delta, out); m.task = task; m.N = N; m.starts = starts; m.req = lambda st: req(task, st[0], st[1]); return m
GOAL = lambda o: o[-1] == 1
BAD = lambda o: o[-1] == 2
def featurize(o):
    f = [0.0] * 7; f[o[0]] = 1.0; return f + [float(o[1]), float(o[2] == 1)]
def instances():
    return [(task, N) for task in TASKS for N in (8, 9, 10)]
def make(idx, which="test"):
    task, N = instances()[idx]; tr, cr, te = split(task, N, idx)
    return build(task, N, {"train": tr, "crit": cr, "test": te}[which])
