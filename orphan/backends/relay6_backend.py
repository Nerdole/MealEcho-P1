import numpy as np
from relay6 import make_instance, CMDS, GOAL, BAD, featurize
from ..core.policy import Policy
from ..core.environment import Environment
sg = lambda a: 1 / (1 + np.exp(-a))
class GRUPolicy(Policy):
    """GRU 16 unites, etat cache quantifie a 1/16 (comme a l'entrainement)."""
    def __init__(self, npz_path, H=16, G=16):
        self.P = dict(np.load(npz_path)); self.H = H; self.G = G; self.n_commands = len(CMDS)
    def initial(self): return np.zeros(self.H)
    def step(self, h, o):
        P = self.P; x = np.array(featurize(o), dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
        n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h; lg = h2 @ P["Wo"] + P["bo"]
        return int(np.argmax(lg)), np.round(h2 * self.G) / self.G, lg
from .relay6_env import relay6_env  # noqa
