"""Etapes lourdes du verificateur (extraites en A31) : executees dans le travailleur sandboxe, ou en processus avec --no-sandbox.
Entree : donnees DEJA validees par le parent (cert, cd, ed). Sortie : {claim: [status, detail]}."""
import tempfile, threading
from ..analysis.function import evaluate_controller
from ..backends.registry import get_env
from ..compilation.c import generate_c
from ..compilation.verify_c import build as build_host, load as load_host, exhaustive_equiv
from ..target.cortexm import build as build_thumb, sizes, disasm_flags, Target
from ..target import timing as _timing
from ..core.controller import CompiledController
V, M, S, T = "VERIFIED", "MISMATCH", "SKIPPED_TOOL_MISSING", "NOT_RECHECKED_TIMEOUT"
BUILD_TIMEOUT = 60; SAT_BUDGET = 40_000_000
def build_controller(cd):
    N = cd["n_states"]; O = len(cd["obs"])
    return CompiledController(assign=cd["assign"], cmd={(k, o): cd["cmd"][k][o] for k in range(N) for o in range(O)}, nxt={(k, o): cd["nxt"][k][o] for k in range(N) for o in range(O)},
                              determined=frozenset(tuple(x) for x in cd["determined"]), obs_ids={tuple(o): i for i, o in enumerate(cd["obs"])}, n_states=N)
def _timing_claim(res, name, cl):
    """Addendum 32 : borne de cycles recalculee ; revendications optionnelles thumb_wcet_w0 / thumb_wcet_w5."""
    if res is None: return (M, "pas d'ELF Thumb pour le modele de cycles")
    try: calc = {k: _timing.model(res[1], name + "_step", w)["bound"] for k, w in (("thumb_wcet_w0", 0), ("thumb_wcet_w5", 5))}
    except Exception as e: return (M, f"modele de cycles inapplicable: {type(e).__name__} {str(e)[:80]}")
    present = [k for k in calc if k in cl]
    if not present: return ("NOT_CLAIMED_COMPUTED", f"borne calculee (non revendiquee): W=0 {calc['thumb_wcet_w0']} cycles, W=5 {calc['thumb_wcet_w5']} cycles")
    for k in present:
        v = cl[k]
        if isinstance(v, bool) or not isinstance(v, int): return ("INVALID", f"{k}: type invalide")
        if v != calc[k]: return (M, f"{k}: revendique {v} != recalcule {calc[k]}")
    return (V, f"borne recalculee: W=0 {calc['thumb_wcet_w0']}, W=5 {calc['thumb_wcet_w5']} cycles (modele statique, non valide sur materiel)")
def heavy_claims(cert, cd, ed, min_timeout=120):
    R = {}; cl = cert["claims"]; name = cert["name"]; ctrl = build_controller(cd); N = cd["n_states"]; O = len(cd["obs"]); src = generate_c(ctrl, name); E = [(n, o, tuple(A), n2) for n, o, A, n2 in ed["edges"]]
    try:
        env = get_env(cert["env"]); fn = evaluate_controller(ctrl, env).value
        R["function"] = (V, "") if all(abs(fn[k] - cl[k]) < 1e-9 for k in ("succ_model", "succ_cert", "touch")) else (M, f"recalcule {fn} vs revendique {[cl[k] for k in ('succ_model', 'succ_cert', 'touch')]}")
        exp = "CERTIFIED_REACHABLE_COMPLETE" if fn["touch"] == 0 else "NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN"; R["closure"] = (V, "") if cl["closure_status"] == exp else (M, f"cloture revendiquee {cl['closure_status']} != {exp}")
    except Exception as e: R["function"] = (M, f"evaluation impossible: {type(e).__name__} {str(e)[:100]}")
    wd = tempfile.mkdtemp()
    try:
        so, err = build_host(src, name, wd, timeout=BUILD_TIMEOUT)
        if so is None: R["compilation_host"] = (M, err[:200])
        else: n, bad = exhaustive_equiv(load_host(so, name), name, ctrl); R["compilation_host"] = (V, f"{n} couples") if bad == 0 else (M, f"{bad} ecarts")
    except Exception as e: R["compilation_host"] = (S if isinstance(e, FileNotFoundError) else M, f"{type(e).__name__} {str(e)[:100]}")
    try:
        res, err = build_thumb(src, name, wd, timeout=BUILD_TIMEOUT)
        R["timing"] = _timing_claim(res, name, cl)
        if res is None: R["implementation_thumb"] = (M, err[:200])
        else:
            sz = sizes(res[1]); fl = disasm_flags(res[1], name); Tg = Target(res[1], name); bad = 0; maxn = 0
            for k in range(N):
                for o in range(O + 3):
                    c, nk, ni = Tg.step(k, o); maxn = max(maxn, ni); ec, en = (ctrl.cmd[(k, o)], ctrl.nxt[(k, o)]) if o < O else (0, k); bad += (c != ec or nk != en)
            msgs = []
            if bad: msgs.append(f"{bad} ecarts d'equivalence")
            if sz.get(".text", 0) != cl["thumb_text"] or sz.get(".rodata", 0) != cl["thumb_rodata"]: msgs.append(f"tailles {sz.get('.text')}/{sz.get('.rodata')} != revendiquees {cl['thumb_text']}/{cl['thumb_rodata']}")
            if sz.get(".data", 0) + sz.get(".bss", 0) != cl["ram_static"]: msgs.append("RAM statique")
            if fl["has_call"] or fl["has_vfp"]: msgs.append("appel ou VFP")
            if maxn != cl["thumb_max_instr"]: msgs.append(f"instructions max {maxn} != {cl['thumb_max_instr']}")
            R["implementation_thumb"] = (V, f"emule Cortex-M4 (Unicorn), {sz.get('.text')}+{sz.get('.rodata')} o, {maxn} instr max") if not msgs else (M, "; ".join(msgs))
    except FileNotFoundError as e: R["implementation_thumb"] = (S, str(e)[:100])
    except Exception as e: R["implementation_thumb"] = (M, f"{type(e).__name__} {str(e)[:100]}")
    try:
        if N != cl["K"]: R["minimality"] = (M, f"K revendique {cl['K']} != etats {N}")
        elif cl["K"] == 1: R["minimality"] = (V, "K = 1")
        elif len(E) * (cl["K"] - 1) ** 2 > SAT_BUDGET or ed["n_hidden"] * (cl["K"] - 1) * O * cl["n_commands"] > SAT_BUDGET: R["minimality"] = (T, "instance SAT trop grande pour la verification bornee")
        else:
            from pysat.solvers import Glucose4
            K = cl["K"] - 1; nh = ed["n_hidden"]; no = O; NC = cl["n_commands"]; nv = [0]
            def new(): nv[0] += 1; return nv[0]
            x = [[new() for _ in range(K)] for _ in range(nh)]; cm = [[[new() for _ in range(NC)] for _ in range(no)] for _ in range(K)]; nx = [[[new() for _ in range(K)] for _ in range(no)] for _ in range(K)]
            s = Glucose4(); add = s.add_clause
            def eo(v):
                add(v); [add([-v[i], -v[j]]) for i in range(len(v)) for j in range(i + 1, len(v))]
            for nn in range(nh): eo(x[nn])
            for k in range(K):
                for o in range(no): eo(cm[k][o]); eo(nx[k][o])
            add([x[0][0]])
            for (n, o, A, n2) in E:
                for k in range(K):
                    add([-x[n][k]] + [cm[k][o][c] for c in A])
                    for k2 in range(K): add([-x[n][k], -nx[k][o][k2], x[n2][k2]])
            tm = threading.Timer(min_timeout, lambda: s.interrupt()); tm.start(); r = s.solve_limited(expect_interrupt=True); tm.cancel(); s.delete()
            R["minimality"] = (V, f"UNSAT a K-1={K}") if r is False else ((M, f"SAT a K-1={K}: K non minimal") if r else (T, f"timeout a K-1={K}"))
    except Exception as e: R["minimality"] = (M, f"arretes inexploitables: {type(e).__name__} {str(e)[:100]}")
    return R
