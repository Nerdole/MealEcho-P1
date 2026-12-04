"""Rapport lisible d'un paquet controleur : `python -m orphan.bundle_report BUNDLE --pubkey KEY [--format text|md|html|json] [-o FICHIER]`.
Lance `orphan verify` (inchange, en sous-processus) et traduit ses revendications avec les formulations prudentes de
l'Evidence Map v0.1. Regle : le rapport ne peut qu'AFFIRMER ce que le verificateur a VERIFIE ; les bornes de preuve
sont fixes et n'en sont jamais retirees, quel que soit le verdict."""
import sys, json, subprocess, html, os

# (claim, libelle quand VERIFIED, libelle quand non verifie)
ASSURANCE = [
    ("authenticity", "Signature valide pour la cle fournie", "Signature non valide pour la cle fournie"),
    ("schema", "Schema : structure du paquet conforme a la specification", "Schema non conforme"),
    ("integrity", "Integrite : fichiers conformes aux empreintes declarees", "Integrite non etablie"),
    ("c_regeneration", "C = tables : le code C est regenere a l'identique depuis les tables", "C != tables (non etabli)"),
    ("implementation_thumb", "Thumb = C : le binaire Cortex-M4 compile depuis le C se comporte comme le C (emulation)", "Thumb = C non etabli"),
    ("minimality", "Minimalite pour les aretes declarees", "Minimalite non etablie"),
    ("function", "Fonction : controle fonctionnel du verificateur reussi sur le modele declare", "Fonction non etablie"),
    ("closure", "Fermeture : toutes les cellules atteintes depuis les departs evalues sont declarees (statut CERTIFIED_REACHABLE_COMPLETE)", "Fermeture non etablie"),
    ("fidelity_edges", "Aretes : controleur conforme a la table d'aretes declaree", "Conformite aux aretes non etablie"),
    ("no_forbidden_deps", "Aucune dependance interdite dans le code C", "Dependances interdites possibles"),
    ("compilation_host", "Compilation hote conforme", "Compilation hote non etablie"),
    ("sandbox", "Verification executee dans un travailleur confine", "Verification non confinee"),
]
# Bornes de preuve : texte FIXE (Evidence Map v0.1), independant du verdict.
BOUNDS = [
    ("timing", "Timing : modele statique de borne de cycles, non valide sur materiel"),
    ("fidelity_to_policy", "Fidelite a la politique apprise : non verifiable depuis le paquet (necessite le modele)"),
    ("generalization", "Generalisation : non etablie"),
]
NOT_SAID = ["Ce rapport ne dit pas que le comportement est garanti hors des aretes declarees.",
            "Il ne dit pas que la borne de cycles est mesuree sur silicium (protocole A45 pret, mesure non faite).",
            "La cle fournie n'est pas authentifiee par une racine de confiance (cles de test) : la signature prouve la coherence avec cette cle, pas l'identite de l'auteur.",
            "Aucune revue independante n'a ete realisee.",
            "Il ne dit pas que le domaine de verification D (departs) correspond aux departs reels du systeme : c'est une question d'integration, hors du verificateur."]

def run_verify(bundle, pubkey, extra=()):
    cmd = [sys.executable, "-m", "orphan.cli", "verify", bundle, "--pubkey", pubkey, *extra]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try: return json.loads(p.stdout)
    except Exception: return dict(verdict="FAIL", claims={"internal_error": dict(status="INVALID", detail=(p.stderr or "sortie illisible")[-200:])}, seconds=0)

def with_scope(r, bundle, require=False, require_dist=False):
    """Addendum 50 : fusionne les controles de portee (orphan.scope, hors gel) dans la sortie du verificateur gele."""
    from .scope import verify_scope
    S = verify_scope(bundle, require, require_dist); cl = dict(r.get("claims", {})); cl.update({k: dict(status=st, detail=d) for k, (st, d) in S.items()})
    bad = any(v.get("status") in ("MISMATCH", "INVALID") for v in cl.values())
    return dict(r, claims=cl, verdict="FAIL" if bad else r.get("verdict"))
def scope_block(cl, bundle):
    sc = None
    try: sc = json.load(open(os.path.join(bundle, "certificate.json"))).get("scope")
    except Exception: pass
    sk = {k: v for k, v in cl.items() if k.startswith("scope_")}
    if not sk or sk.get("scope_present", {}).get("status") == "NOT_DECLARED": return dict(declared=False, established=False, text="Portee non declaree dans le certificat : le domaine de verification est implicite (departs de l'environnement reconstruits par le verificateur)")
    est = all(v.get("status") == "VERIFIED" for v in sk.values()) and "scope_closure" in sk and isinstance(sc, dict) and cl.get("authenticity", {}).get("status") == "VERIFIED"
    d = sc.get("domain", {}) if isinstance(sc, dict) and isinstance(sc.get("domain"), dict) else {}; ass = sc.get("assumptions") if isinstance(sc, dict) and isinstance(sc.get("assumptions"), list) else []
    info = dict(n_starts=d.get("n_starts"), hash12=str(d.get("hash"))[:12], protocol_id=sc.get("protocol_id") if isinstance(sc, dict) else None, assumptions=ass, closure_status_D=sc.get("closure_status_D") if isinstance(sc, dict) else None)
    if est: txt = "Portee verifiee : D = %s departs listes (empreinte %s) ; fermeture recalculee par parcours exhaustif depuis D : %s ; protocole %s ; hypotheses : %s" % (info["n_starts"], info["hash12"], info["closure_status_D"], info["protocol_id"], " ; ".join(ass))
    if est and isinstance(sc.get("disturbance"), dict):
        from .a58_scope import summary
        txt += " ; Sous perturbation declaree (modele de perturbation, NON nominale, aucune garantie sur le systeme reel) : " + summary(sc["disturbance"])
    if est: pass
    else: txt = "Portee NON etablie (%s%s) ; valeurs declarees non verifiees : D = %s departs, empreinte %s, protocole %s" % (", ".join("%s=%s" % (k, v.get("status")) for k, v in sk.items() if v.get("status") != "VERIFIED"), ("" if cl.get("authenticity", {}).get("status") == "VERIFIED" else "paquet non authentifie"), info["n_starts"], info["hash12"], info["protocol_id"])
    return dict(declared=True, established=est, text=txt, **info)
def cert_claims(bundle):
    try: return json.load(open(os.path.join(bundle, "certificate.json"))).get("claims", {})
    except Exception: return {}
def build(r, bundle):
    cl = r.get("claims", {}); ok = lambda k: cl.get(k, {}).get("status") == "VERIFIED"; cc = cert_claims(bundle); cs = cc.get("closure_status"); touch = cc.get("touch")
    closure_ok = cs == "CERTIFIED_REACHABLE_COMPLETE"; rows = []; sb = scope_block(cl, bundle); dnc = sb["established"] and sb.get("closure_status_D") != "CERTIFIED_REACHABLE_COMPLETE"
    if dnc: closure_ok = False
    for k, yes, no in ASSURANCE:
        if k == "closure" and ok("closure") and not closure_ok: continue
        c = cl.get(k, {}); rows.append(dict(claim=k, ok=ok(k), text=(yes + (" [" + c.get("detail") + "]" if k == "minimality" and c.get("detail") else "")) if ok(k) else no, status=c.get("status", "ABSENT"), detail=c.get("detail", "")))
    k_ = cl.get("minimality", {}).get("detail", "")
    bounds = []
    for k, txt in BOUNDS:
        c = cl.get(k, {}); d = c.get("detail", "")
        if k == "timing" and d: txt += " (" + d.replace("borne calculee (non revendiquee): ", "borne calculee : ") + ")"
        bounds.append(dict(claim=k, text=txt, status=c.get("status", "ABSENT")))
    if ok("closure") and dnc and cs == "CERTIFIED_REACHABLE_COMPLETE":
        bounds.insert(0, dict(claim="closure_status", text="Fermeture NON certifiee sur le domaine D declare (%s departs) : des cellules non declarees sont atteintes depuis D (statut %s) ; la fermeture certifiee pour les departs de l'environnement du verificateur ne s'etend pas a D" % (sb["n_starts"], sb["closure_status_D"]), status=str(sb["closure_status_D"])))
    elif ok("closure") and not closure_ok:
        pct = ("%.0f %% des departs evalues" % (100 * touch)) if isinstance(touch, (int, float)) else "une partie des departs evalues"
        bounds.insert(0, dict(claim="closure_status", text="Fermeture NON certifiee : %s atteignent une cellule non declaree par le paquet (statut %s) ; comportement de ces cellules non garanti" % (pct, cs), status=str(cs)))
    if ok("closure") and closure_ok:
        bounds.insert(0, dict(claim="closure_scope", text="Portee de la fermeture : etablie pour les departs evalues par le verificateur ; non etablie pour d'autres distributions de departs", status="BOUND"))
    known = {k for k, _, _ in ASSURANCE} | {k for k, _ in BOUNDS} | {k for k, v in cl.items() if k.startswith("scope_") and v.get("status") in ("VERIFIED", "NOT_DECLARED")}
    extra = [dict(claim=k, status=v.get("status"), detail=v.get("detail", "")) for k, v in cl.items() if k not in known]
    return dict(bundle=bundle, verdict=r.get("verdict"), verifier_version=r.get("verifier_version"), seconds=r.get("seconds"),
                package_verified=(r.get("verdict") == "PASS"), assurance=rows, bounds=bounds, other=extra, not_said=NOT_SAID,
                minimality_detail=k_, scope=sb)

def text(R):
    L = [("PACKAGE VERIFIED" if R["package_verified"] else "PACKAGE NOT VERIFIED (verdict %s)" % R["verdict"]), "Paquet : " + R["bundle"], ""]
    for a in R["assurance"]:
        L.append(("[OK]  " if a["ok"] else "[!!]  ") + a["text"] + ("" if a["ok"] or not a["detail"] else " -- " + a["detail"]))
    sc = R["scope"]; L += ["", "PORTEE (domaine de verification D)", ("[OK]  " if sc["established"] else "[~~]  " if not sc["declared"] else "[!!]  ") + sc["text"]]
    L += ["", "BORNES DE PREUVE (toujours applicables)"]
    L += ["[~~]  " + b["text"] for b in R["bounds"]]
    if R["other"]: L += ["", "AUTRES REVENDICATIONS"] + ["[!!]  %s: %s %s" % (e["claim"], e["status"], e["detail"]) for e in R["other"]]
    L += ["", "CE QUE CE RAPPORT NE DIT PAS"] + ["- " + s for s in R["not_said"]]
    L += ["", "Verificateur v%s, %.1f s" % (R["verifier_version"], R["seconds"] or 0)]
    return "\n".join(L)

def md(R):
    L = ["# " + ("Package verified" if R["package_verified"] else "Package NOT verified (%s)" % R["verdict"]), "", "`%s`" % R["bundle"], "", "## Verifie", ""]
    L += [("- ✓ " if a["ok"] else "- ✗ ") + a["text"] + ("" if a["ok"] or not a["detail"] else " — " + a["detail"]) for a in R["assurance"]]
    sc = R["scope"]; L += ["", "## Portée (domaine de vérification D)", "", ("- ✓ " if sc["established"] else "- ⚠ " if not sc["declared"] else "- ✗ ") + sc["text"]]
    L += ["", "## Bornes de preuve", ""] + ["- ⚠ " + b["text"] for b in R["bounds"]]
    if R["other"]: L += ["", "## Autres revendications", ""] + ["- ✗ %s : %s %s" % (e["claim"], e["status"], e["detail"]) for e in R["other"]]
    L += ["", "## Ce que ce rapport ne dit pas", ""] + ["- " + s for s in R["not_said"]]
    L += ["", "_Verificateur v%s, %.1f s_" % (R["verifier_version"], R["seconds"] or 0)]
    return "\n".join(L)

def page(R):
    e = html.escape
    li = lambda cls, sym, t: '<li class="%s"><b>%s</b> %s</li>' % (cls, sym, e(t))
    items = "".join(li("ok" if a["ok"] else "bad", "✓" if a["ok"] else "✗", a["text"] + ("" if a["ok"] or not a["detail"] else " — " + a["detail"])) for a in R["assurance"])
    bnds = "".join(li("warn", "⚠", b["text"]) for b in R["bounds"])
    oth = "".join(li("bad", "✗", "%s : %s %s" % (x["claim"], x["status"], x["detail"])) for x in R["other"])
    ns = "".join("<li>%s</li>" % e(s) for s in R["not_said"])
    t = "Package verified" if R["package_verified"] else "Package NOT verified (%s)" % R["verdict"]
    return ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>%s</title>"
            "<style>:root{--bg:#fff;--fg:#1a1a1a;--ok:#1a7f37;--bad:#b42318;--warn:#9a6700;--mut:#666}@media(prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--ok:#4ac26b;--bad:#ff7b72;--warn:#e3b341;--mut:#aaa}}"
            "body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui;max-width:760px;margin:0 auto;padding:24px 16px}ul{list-style:none;padding:0}li{padding:4px 0}"
            ".ok b{color:var(--ok)}.bad b{color:var(--bad)}.warn b{color:var(--warn)}code,small{color:var(--mut)}h1{color:var(--%s)}</style>"
            "<h1>%s</h1><code>%s</code><h2>Vérifié</h2><ul>%s</ul><h2>Portée (D)</h2><ul>%s</ul><h2>Bornes de preuve</h2><ul>%s</ul>%s<h2>Ce que ce rapport ne dit pas</h2><ul>%s</ul>"
            "<small>Vérificateur v%s, %.1f s</small>") % (e(t), "ok" if R["package_verified"] else "bad", e(t), e(R["bundle"]), items, li("ok" if R["scope"]["established"] else "warn" if not R["scope"]["declared"] else "bad", "✓" if R["scope"]["established"] else "⚠" if not R["scope"]["declared"] else "✗", R["scope"]["text"]), bnds,
            ("<h2>Autres revendications</h2><ul>%s</ul>" % oth) if oth else "", ns, e(str(R["verifier_version"])), R["seconds"] or 0)

if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(f, d=None):
        if f in a: i = a.index(f); v = a[i + 1] if i + 1 < len(a) else d; del a[i:i + 2]; return v
        return d
    fmt = opt("--format", "text"); out = opt("-o"); pk = opt("--pubkey"); rs = "--require-scope" in a; a = [x for x in a if x != "--require-scope"]
    if not a or not pk: print(__doc__); sys.exit(2)
    R = build(with_scope(run_verify(a[0], pk), a[0], rs), a[0])
    s = dict(text=text, md=md, html=page, json=lambda R: json.dumps(R, indent=1, ensure_ascii=False))[fmt](R)
    if out: open(out, "w", encoding="utf-8").write(s)
    else: print(s)
    sys.exit(0 if R["package_verified"] else 1)
