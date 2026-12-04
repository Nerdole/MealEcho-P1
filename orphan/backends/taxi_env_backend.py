import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import taxi_env as T
from ..core.environment import Environment
def taxi_env(which):
    """which : trainB | testB (partage par couples, principal) ; trainA | testA (partage par positions, secondaire)."""
    tr, te = (T.split_pairs()[:2] if which.endswith("B") else T.split()); S = tr if which.startswith("train") else te
    return Environment(starts=[(s, "ok") for s in S], out=T.out, delta=T.delta, is_goal=T.GOAL, is_bad=T.BAD, n_commands=6, name=f"taxi/{which}")
def taxi_featurize(o): return T.featurize(o)
