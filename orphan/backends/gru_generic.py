import numpy as np
from ..core.policy import Policy
sg = lambda a: 1 / (1 + np.exp(-a))
class GenericGRUPolicy(Policy):
    """GRU a 16 unites (etat cache quantifie a 1/16) ; featurize et nombre de commandes fournis par le backend."""
    def __init__(self, npz_path, featurize, n_commands, H=16, G=16):
        self.P = dict(np.load(npz_path)); self.H = H; self.G = G; self.f = featurize; self.n_commands = n_commands
    def initial(self): return np.zeros(self.H)
    def step(self, h, o):
        P = self.P; x = np.array(self.f(o), dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
        n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h; lg = h2 @ P["Wo"] + P["bo"]
        return int(np.argmax(lg)), np.round(h2 * self.G) / self.G, lg
