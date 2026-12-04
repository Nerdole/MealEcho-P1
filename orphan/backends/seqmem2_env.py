from seqmem2 import make, CMDS, GOAL, BAD, featurize
from ..core.environment import Environment
def seqmem2_env(idx, which="test"):
    m = make(idx, which)
    return Environment(starts=list(m.starts), out=m.out, delta=lambda x, c: m.delta(x, CMDS[c]), is_goal=GOAL, is_bad=BAD, n_commands=len(CMDS), name=f"seqmem2/{idx}/{which}"), m
def seqmem2_featurize(o): return featurize(o)
