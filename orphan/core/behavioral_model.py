from dataclasses import dataclass, field
from typing import Dict, Tuple
import numpy as np
@dataclass
class BehavioralModel:
    """Niveau B : transitions observees de la politique sur un environnement.
    edges: (noeud_cache, obs_id, commande, noeud_cache') -> logits au pas considere."""
    edges: Dict[Tuple[int, int, int, int], np.ndarray]
    n_hidden: int
    obs_ids: Dict[object, int]
    n_commands: int
    scope: dict = field(default_factory=dict)
    def margins(self): return {k: _margin(l) for k, l in self.edges.items()}
def _margin(lg): s = np.sort(lg); return float(s[-1] - s[-2])
