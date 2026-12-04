import json, subprocess
from ..core.result import Result, EXACT, NOT_APPLICABLE
def _gcc():
    try: return subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    except Exception: return "unknown"
def qualification_report(policy_name, env_name, model_scope, complexity, function, compile_info=None, target="host/x86_64"):
    """Rapport de qualification au schema Orphane : chaque champ = statut + portee. Closure n'est jamais promue en garantie globale."""
    touch = function.value["touch"] if function else None
    closure = (dict(status="CERTIFIED_REACHABLE_COMPLETE", scope="cases atteignables depuis tous les departs de l'environnement connu") if touch == 0.0
               else dict(status="NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN", scope="cases non determinees touchees depuis les departs", touch_fraction=touch)) if function else dict(status="NOT_APPLICABLE")
    comp = (Result(EXACT, value=compile_info["pairs"], certificate="exhaustive_tables_plus_out_of_table", scope=dict(backend="C", **compile_info)).to_dict() if compile_info else Result(NOT_APPLICABLE).to_dict())
    return dict(policy=policy_name, task=env_name,
                fidelity=dict(status="verified_on_observed_edges", scope=model_scope),
                closure=closure, compilation=comp,
                implementation=dict(status="host", toolchain=_gcc(), target=target),
                function=function.to_dict() if function else None,
                generalization=dict(status="NOT_TESTED"),
                complexity=complexity.to_dict())
def dump(report, path): json.dump(report, open(path, "w"), indent=1, default=str)
