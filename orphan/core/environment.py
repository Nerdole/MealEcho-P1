from dataclasses import dataclass
from typing import Callable, Sequence, Any
@dataclass
class Environment:
    """Environnement fini et connu (verification exhaustive possible)."""
    starts: Sequence[Any]
    out: Callable[[Any], Any]          # etat -> observation (hashable)
    delta: Callable[[Any, int], Any]   # (etat, indice de commande) -> etat
    is_goal: Callable[[Any], bool]
    is_bad: Callable[[Any], bool]
    n_commands: int
    name: str = ""
