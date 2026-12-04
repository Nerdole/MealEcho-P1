"""usage: python -m orphan.cli analyze GRU.npz INSTANCE_SEED [theta] -> rapport JSON sur stdout"""
import sys, json
from .backends.relay6_backend import GRUPolicy, relay6_env
from .analysis.extract import extract_model
from .analysis.complexity import minimal_controller
from .analysis.function import evaluate_controller
from .reports.certificate import qualification_report
if __name__ == "__main__" and sys.argv[1] == "analyze":
    pol = GRUPolicy(sys.argv[2]); env, _ = relay6_env(int(sys.argv[3])); model = extract_model(pol, env); theta = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    cx, ctrl = minimal_controller(model, theta); fn = evaluate_controller(ctrl, env) if ctrl else None
    print(json.dumps(qualification_report("GRU-16", env.name, model.scope, cx, fn), indent=1, default=str))
if __name__ == "__main__" and sys.argv[1] == "keygen":
    from .verify.sign import keygen; keygen(sys.argv[2]); print("cles ecrites:", sys.argv[2] + ".key.json (PRIVEE), " + sys.argv[2] + ".pub.json")
if __name__ == "__main__" and sys.argv[1] == "sign":
    from .verify.sign import sign_bundle; a = sys.argv[4:]; sa = a[a.index("--signed-at") + 1] if "--signed-at" in a and a.index("--signed-at") + 1 < len(a) else None
    sign_bundle(sys.argv[2], sys.argv[3], sa); print("signe:", sys.argv[2], f"(v2, signed_at={sa})" if sa else "(v1)")
if __name__ == "__main__" and sys.argv[1] == "verify":
    from .verify.verifier import verify_bundle
    args = sys.argv[2:]; pk = None; sb = "--no-sandbox" not in args; args = [x for x in args if x != "--no-sandbox"]
    if "--pubkey" in args: i = args.index("--pubkey"); pk = args[i + 1] if i + 1 < len(args) else "__missing__"; del args[i:i + 2]
    ts = at = None
    for flag in ("--trust-store", "--at"):
        if flag in args:
            i = args.index(flag); v = args[i + 1] if i + 1 < len(args) else "__missing__"; del args[i:i + 2]
            if flag == "--trust-store": ts = v
            else: at = v
    try: r = verify_bundle(args[0] if args else None, pubkey=pk, sandbox=sb, trust_store=ts, at=at)
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        r = dict(verdict="FAIL", claims={"internal_error": dict(status="INVALID", detail=type(e).__name__)}, seconds=0)
    print(json.dumps(r, indent=1)); sys.exit(0 if r["verdict"] == "PASS" else 1)
if __name__ == "__main__" and sys.argv[1] == "freeze-check":
    from .freeze.check import check
    a = sys.argv[2:]; pk = a[a.index("--pubkey") + 1] if "--pubkey" in a and a.index("--pubkey") + 1 < len(a) else None
    ok, why = check(pk, golden="--no-golden" not in a) if pk else (False, ["--pubkey requis"])
    print(json.dumps(dict(freeze="PASS" if ok else "FAIL", reasons=why), indent=1)); sys.exit(0 if ok else 1)
if __name__ == "__main__" and sys.argv[1] == "freeze-make":
    from .freeze.check import make; print("manifeste ecrit:", make(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "1.0"), "fichiers")
