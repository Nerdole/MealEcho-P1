"""Verification du code C genere (compile + charge via ctypes)."""
import ctypes, os, subprocess, tempfile
def build(src, name, workdir, timeout=None):
    c = os.path.join(workdir, name + ".c"); so = os.path.join(workdir, name + ".so"); open(c, "w").write(src)
    r = subprocess.run(["gcc", "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", c, "-o", so], capture_output=True, text=True, timeout=timeout)
    return (None, r.stderr) if r.returncode else (so, "")
def load(so, name):
    lib = ctypes.CDLL(so); lib[f"{name}_step"].argtypes = [ctypes.POINTER(ctypes.c_uint), ctypes.c_uint]; lib[f"{name}_step"].restype = ctypes.c_uint; lib[f"{name}_initial"].restype = ctypes.c_uint; return lib
def exhaustive_equiv(lib, name, ctrl):
    """Tous les (etat, obs) avec obs dans [0, N_OBS+2] : commande et etat suivant du C = ceux du controleur Python."""
    O = len(ctrl.obs_ids); n = bad = 0; step = lib[f"{name}_step"]
    if lib[f"{name}_initial"]() != ctrl.initial_state: bad += 1
    for k in range(ctrl.n_states):
        for o in range(O + 3):
            st = ctypes.c_uint(k); c = step(ctypes.byref(st), o); n += 1
            ec, en = (ctrl.cmd[(k, o)], ctrl.nxt[(k, o)]) if o < O else (0, k)
            bad += (c != ec or st.value != en)
    return n, bad
def closed_loop(lib, name, ctrl, env, horizon=80):
    step = lib[f"{name}_step"]; ok = cert = touch = 0
    for s in env.starts:
        st = ctypes.c_uint(lib[f"{name}_initial"]()); x = s; touched = False; succ = False
        for _ in range(horizon):
            o = env.out(x)
            if env.is_bad(o): break
            if env.is_goal(o): succ = True; break
            if o not in ctrl.obs_ids: touched = True; c = 0
            else:
                oi = ctrl.obs_ids[o]
                if (st.value, oi) not in ctrl.determined: touched = True
                c = step(ctypes.byref(st), oi)
            x = env.delta(x, c)
        ok += succ; cert += (succ and not touched); touch += touched
    n = len(env.starts); return dict(succ_model=ok / n, succ_cert=cert / n, touch=touch / n)
