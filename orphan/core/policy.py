from abc import ABC, abstractmethod
class Policy(ABC):
    """Niveau A : comportement appris (boite noire a etat). Le backend fournit la quantification de l'etat cache."""
    n_commands: int
    @abstractmethod
    def initial(self): ...
    @abstractmethod
    def step(self, h, obs):
        """-> (indice de commande argmax, nouvel etat cache hashable-convertible, logits)"""
