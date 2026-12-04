from relay6 import make_instance, CMDS, GOAL, BAD
from ..core.environment import Environment
def relay6_env(seed):
    m = make_instance(seed)
    return Environment(starts=list(m.starts), out=m.out, delta=lambda x, c: m.delta(x, CMDS[c]), is_goal=GOAL, is_bad=BAD, n_commands=len(CMDS), name=f"relay6/{seed}"), m
