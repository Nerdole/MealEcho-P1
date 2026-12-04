"""Lanceur de processus confine : Landlock (fichiers, TCP, signaux, sockets abstraits) + rlimits + setsid + uid 65534 (si root) + no_new_privs."""
import os, sys, ctypes, json, subprocess, tempfile, shutil, resource, signal, glob
PROJECT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
A_EXEC, A_WRITE, A_READ, A_RDIR, A_RMDIR, A_RMFILE, A_MCHAR, A_MDIR, A_MREG, A_MSOCK, A_MFIFO, A_MBLK, A_MSYM, A_REFER, A_TRUNC, A_IOCTL = [1 << i for i in range(16)]
ALL_FS = (1 << 16) - 1; NET_BIND, NET_CONN = 1, 2; SCOPE_ABSTRACT, SCOPE_SIGNAL = 1, 2
RO = A_EXEC | A_READ | A_RDIR; RO_FILE = A_EXEC | A_READ; RW_DIR = A_WRITE | A_READ | A_RDIR | A_RMDIR | A_RMFILE | A_MDIR | A_MREG | A_MSYM | A_TRUNC
class _RulesetAttr(ctypes.Structure): _fields_ = [("handled_access_fs", ctypes.c_uint64), ("handled_access_net", ctypes.c_uint64), ("scoped", ctypes.c_uint64)]
class _PathBeneath(ctypes.Structure): _pack_ = 1; _fields_ = [("allowed_access", ctypes.c_uint64), ("parent_fd", ctypes.c_int32)]
def landlock_abi():
    try: return ctypes.CDLL(None, use_errno=True).syscall(444, None, 0, 1)
    except Exception: return -1
def available():
    if os.environ.get("ORPHAN_TEST_MODE") == "1" and os.environ.get("ORPHAN_TEST_NO_SANDBOX") == "1": return False
    return landlock_abi() >= 6 and os.path.isdir("/proc")
def _confine(sandbox_dir, cpu=100, mem=2 << 30):
    """Appele dans l'enfant avant exec."""
    os.setsid(); libc = ctypes.CDLL(None, use_errno=True)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0)); resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu)); resource.setrlimit(resource.RLIMIT_AS, (mem, mem)); resource.setrlimit(resource.RLIMIT_FSIZE, (20 << 20, 20 << 20))
    resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256)); resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))
    abi = landlock_abi(); fs = ALL_FS if abi >= 5 else ALL_FS & ~A_IOCTL; attr = _RulesetAttr(fs, NET_BIND | NET_CONN, SCOPE_ABSTRACT | SCOPE_SIGNAL)
    fd = libc.syscall(444, ctypes.byref(attr), ctypes.sizeof(attr), 0)
    if fd < 0: os._exit(120)
    def allow(path, access):
        try: pfd = os.open(path, os.O_PATH)
        except OSError: return
        isdir = os.path.isdir(path); acc = access if isdir else (access & (A_EXEC | A_READ | A_WRITE | A_TRUNC))
        rule = _PathBeneath(acc & fs, pfd)
        if libc.syscall(445, fd, 1, ctypes.byref(rule), 0) != 0: os._exit(121)
        os.close(pfd)
    for p in ("/usr", "/lib", "/lib64", "/etc", "/proc", "/bin", "/sbin"): allow(p, RO)
    allow("/dev/null", A_READ | A_WRITE); allow("/dev/urandom", A_READ)
    allow(PROJECT, A_RDIR)  # listage seul (import) ; lecture de fichiers limitee a orphan/ et *.py racine
    allow(os.path.join(PROJECT, "orphan"), RO)
    for f in glob.glob(os.path.join(PROJECT, "*.py")): allow(f, RO_FILE)
    allow(sandbox_dir, RW_DIR)
    if os.geteuid() == 0:
        os.chown(sandbox_dir, 65534, 65534); os.setgroups([]); os.setgid(65534); os.setuid(65534)
    if libc.prctl(38, 1, 0, 0, 0) != 0: os._exit(122)
    if libc.syscall(446, fd, 0) != 0: os._exit(123)
    os.close(fd)
def run_confined(args, stdin_text="", timeout=120, extra_env=None):
    """-> dict(rc, stdout, stderr, timed_out, sandbox_dir_removed). args : arguments de python3 -I -c ..."""
    sd = tempfile.mkdtemp(prefix="orphan_sbx_"); os.chmod(sd, 0o700)
    env = {"PATH": "/usr/bin:/bin", "TMPDIR": sd, "HOME": sd, "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
    for k in ("ORPHAN_TEST_MODE", "ORPHAN_TEST_WORKER_FAULT"): 
        if k in os.environ: env[k] = os.environ[k]
    env.update(extra_env or {})
    try:
        p = subprocess.Popen([sys.executable, "-I"] + args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=sd, env=env, preexec_fn=lambda: _confine(sd), close_fds=True)
        try: out, err = p.communicate(stdin_text, timeout=timeout); to = False
        except subprocess.TimeoutExpired:
            try: os.killpg(p.pid, signal.SIGKILL)
            except Exception: p.kill()
            out, err = p.communicate(); to = True
        try: os.killpg(p.pid, signal.SIGKILL)
        except Exception: pass
        return dict(rc=p.returncode, stdout=out, stderr=err[-500:], timed_out=to)
    finally: shutil.rmtree(sd, ignore_errors=True)
WORKER_ARGS = ["-c", f"import sys; sys.path.insert(0, {PROJECT!r}); import orphan.verify.worker as w; w.main()"]
def run_heavy(cert, cd, ed, min_timeout=120):
    t = float(os.environ.get("ORPHAN_WORKER_TIMEOUT", 120)) if os.environ.get("ORPHAN_TEST_MODE") == "1" else 120.0
    r = run_confined(WORKER_ARGS, json.dumps(dict(cert=cert, cd=cd, ed=ed, min_timeout=min_timeout)), timeout=t)
    if r["timed_out"]: return None, "timeout du travailleur"
    if r["rc"] != 0: return None, f"fin anormale du travailleur (code {r['rc']})"
    try:
        j = json.loads(r["stdout"]); return {k: (v[0], v[1]) for k, v in j["claims"].items()}, ""
    except Exception: return None, "sortie du travailleur invalide"
