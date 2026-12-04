"""Addendum 50 T5 : le rapport reproduit D, A, Pi du certificat ; coherence fermeture/portee ; regle A49 conservee. usage: python -m orphan.a50_t5"""
import glob, json, os
from concurrent.futures import ThreadPoolExecutor
from .bundle_report import run_verify, with_scope, build, text
from .test_report_rule import check as rule_check
KA = "results_margin/orphan/keys/A.pub.json"; OUT = "results_margin/orphan/a50_t5.json"
def one(b):
    cert = json.load(open(b + "/certificate.json")); sc = cert["scope"]; d = sc["domain"]; r = with_scope(run_verify(b, KA), b, True); R = build(r, b); t = text(R); S = R["scope"]; errs = []
    if not (S["declared"] and S["established"]): errs.append("portee non etablie dans le rapport")
    for k, v in (("n_starts", d["n_starts"]), ("hash12", d["hash"][:12]), ("protocol_id", sc["protocol_id"]), ("assumptions", sc["assumptions"]), ("closure_status_D", sc["closure_status_D"])):
        if S.get(k) != v: errs.append(f"bloc portee {k} != certificat")
    for needle in [str(d["n_starts"]), d["hash"][:12], sc["protocol_id"], sc["closure_status_D"]] + sc["assumptions"]:
        if needle not in t: errs.append(f"texte sans {needle[:30]!r}")
    rows = {a["claim"] for a in R["assurance"]}; bnd = {x["claim"] for x in R["bounds"]}; cs = cert["claims"]["closure_status"]
    if sc["closure_status_D"] != "CERTIFIED_REACHABLE_COMPLETE" and "closure" in rows: errs.append("ligne closure affichee alors que D non certifie")
    if sc["closure_status_D"] == "CERTIFIED_REACHABLE_COMPLETE" and cs == "CERTIFIED_REACHABLE_COMPLETE" and "closure" not in rows: errs.append("ligne closure absente alors que certifiee sur D")
    if "ne dit pas que le domaine de verification D" not in t: errs.append("limite question 2 absente")
    return dict(bundle=b, errs=errs, verified=R["package_verified"])
if __name__ == "__main__":
    B = sorted(glob.glob("results_margin/orphan/scoped/S0/*")); 
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, B))
    print("T5 :", sum(not x["errs"] for x in res), "/", len(res), "| exemples d'erreurs:", [x for x in res if x["errs"]][:3])
    with ThreadPoolExecutor(6) as ex: legacy = list(ex.map(rule_check, sorted(glob.glob("results_margin/orphan/bundles/*/")) + sorted(glob.glob("results_margin/orphan/bundles_seq/*/")) + sorted(glob.glob("results_margin/taxi/bundles/*/"))))
    print("regle A49 rejouee (rapport stock, avec bloc portee 'non declaree') :", sum(not e for _, e in legacy), "/", len(legacy), [x for x in legacy if x[1]][:2])
    json.dump(dict(T5=res, legacy=[(b, e) for b, e in legacy]), open(OUT, "w"), indent=1)
