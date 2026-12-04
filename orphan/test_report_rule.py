"""Propriete testee : aucune propriete NON certifiee n'est presentee comme certifiee dans le rapport humain. usage: python -m orphan.test_report_rule"""
import glob, json, os, sys, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
from .bundle_report import run_verify, build, text, md, page, ASSURANCE, BOUNDS
KA = "results_margin/orphan/keys/A.pub.json"
def check(bundle, extra=()):
    r = run_verify(bundle, KA, extra); R = build(r, bundle); cl = r.get("claims", {}); errs = []; certs = os.path.join(bundle, "certificate.json")
    try: cs = json.load(open(certs))["claims"].get("closure_status")
    except Exception: cs = None
    rows = {a["claim"]: a for a in R["assurance"]}; bnd = {b["claim"]: b for b in R["bounds"]}; other = {o["claim"] for o in R["other"]}
    for k, _, _ in ASSURANCE:
        st = cl.get(k, {}).get("status"); a = rows.get(k)
        if k == "closure" and st == "VERIFIED" and cs != "CERTIFIED_REACHABLE_COMPLETE":
            if a is not None: errs.append("closure non certifiee presentee comme ligne d'assurance")
            if "closure_status" not in bnd: errs.append("closure non certifiee absente des bornes")
            continue
        if a is None: errs.append(f"{k} absent de l'assurance"); continue
        if a["ok"] != (st == "VERIFIED"): errs.append(f"{k}: ok={a['ok']} mais statut verificateur={st}")
    for k, v in cl.items():
        if v.get("status") not in ("VERIFIED",) and k not in rows and k not in bnd and k not in other: errs.append(f"{k}: statut {v.get('status')} absent du rapport")
    for k in ("timing", "fidelity_to_policy", "generalization"):
        if k not in bnd: errs.append(f"borne {k} absente")
    t = text(R)
    if R["package_verified"] and any(not a["ok"] for a in R["assurance"]): errs.append("PACKAGE VERIFIED avec ligne non OK")
    if R["package_verified"] and not t.startswith("PACKAGE VERIFIED"): errs.append("entete incoherent")
    if (not R["package_verified"]) and t.startswith("PACKAGE VERIFIED"): errs.append("entete verifie alors que le verdict n'est pas PASS")
    return bundle, errs
if __name__ == "__main__":
    B = sorted(glob.glob("results_margin/orphan/bundles/*/")) + sorted(glob.glob("results_margin/orphan/bundles_seq/*/")) + sorted(glob.glob("results_margin/taxi/bundles/*/")); B = [b.rstrip("/") for b in B]
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(check, B))
    bad = [(b, e) for b, e in res if e]; print("paquets testes:", len(res), "violations:", len(bad))
    for b, e in bad[:10]: print(b, e)
    sys.exit(1 if bad else 0)
