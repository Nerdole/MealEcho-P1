from ..core.result import Result, EXACT
def evaluate_controller(ctrl, env, horizon=80):
    """Verification exhaustive sur les departs de l'environnement fini. -> Result(EXACT) dont value = dict de fractions.
    succ_model : cases non determinees completees par le modele SAT (obs jamais vue : commande 0, etat inchange).
    succ_cert  : succes sans visiter aucune case non determinee (garanti quelle que soit la completion)."""
    ok = cert = touch = 0
    for s in env.starts:
        k = ctrl.initial_state; x = s; touched = False; succ = False
        for _ in range(horizon):
            o = env.out(x)
            if env.is_bad(o): break
            if env.is_goal(o): succ = True; break
            if o not in ctrl.obs_ids: touched = True; c = 0
            else:
                oi = ctrl.obs_ids[o]
                if (k, oi) not in ctrl.determined: touched = True
                c = ctrl.cmd[(k, oi)]; k = ctrl.nxt[(k, oi)]
            x = env.delta(x, c)
        ok += succ; cert += (succ and not touched); touch += touched
    n = len(env.starts)
    return Result(EXACT, value=dict(succ_model=ok / n, succ_cert=cert / n, touch=touch / n), certificate="exhaustive_on_finite_environment_starts", scope=dict(n_starts=n, horizon=horizon, env=env.name))
