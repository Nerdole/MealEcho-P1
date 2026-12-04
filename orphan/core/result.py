"""Type de resultat commun : un nombre n'est jamais presente comme exact sans statut ni certificat."""
from dataclasses import dataclass, field
from typing import Any, Optional
EXACT, CENSORED, FAILED, INVALID, NOT_APPLICABLE = "EXACT", "CENSORED", "FAILED", "INVALID", "NOT_APPLICABLE"
@dataclass
class Result:
    status: str
    value: Any = None                 # renseigne uniquement si status == EXACT
    lower_bound: Optional[float] = None
    certificate: Optional[str] = None # ex. "verified_on_observed_edges"
    scope: dict = field(default_factory=dict)     # portee du certificat (nb d'aretes, instances, quantification...)
    evidence: dict = field(default_factory=dict)
    reason: Optional[str] = None
    def __post_init__(self):
        if self.status != EXACT and self.value is not None: raise ValueError("value interdite hors statut EXACT")
        if self.status == CENSORED and self.lower_bound is None: raise ValueError("CENSORED exige lower_bound")
    def to_dict(self): return dict(status=self.status, value=self.value, lower_bound=self.lower_bound, certificate=self.certificate, scope=self.scope, evidence=self.evidence, reason=self.reason)
