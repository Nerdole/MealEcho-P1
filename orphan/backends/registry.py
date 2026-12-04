"""Registre d'environnements (utilise par le verificateur : ne charge AUCUNE politique)."""
def get_env(spec):
    if spec["backend"] == "relay6":
        from .relay6_env import relay6_env; return relay6_env(spec["seed"])[0]
    if spec["backend"] == "seqmem2":
        from .seqmem2_env import seqmem2_env; return seqmem2_env(spec["idx"], spec.get("which", "test"))[0]
    if spec["backend"] == "taxi":
        from .taxi_env_backend import taxi_env; return taxi_env(("trainB", "testB", "trainA", "testA")[spec["idx"]])
    raise ValueError(f"backend inconnu: {spec['backend']}")
