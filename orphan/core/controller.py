from dataclasses import dataclass
from typing import Dict, Tuple
@dataclass
class CompiledController:
    """Niveau C : automate de Mealy fini. determined = cases (etat, obs_id) contraintes par au moins une arete."""
    assign: list                       # noeud cache -> etat de l'automate
    cmd: Dict[Tuple[int, int], int]
    nxt: Dict[Tuple[int, int], int]
    determined: frozenset
    obs_ids: dict
    n_states: int
    @property
    def initial_state(self): return self.assign[0]
