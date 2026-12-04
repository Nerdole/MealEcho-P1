"""Addendum 57 : reproduction automatique et garde de non-regression. Module HORS du gel.
usage:
  python -m orphan.reproduce                 # niveau 'check' (~3 min) : rejoue ce qui est deterministe a partir des donnees stockees
  python -m orphan.reproduce --capture       # (re)ecrit les references (a n'utiliser qu'apres revue humaine d'un changement voulu)
  python -m orphan.reproduce --full          # + A50 T2 (fautes) et T3, plus longs
  python -m orphan.reproduce --selftest-only # prouve que la garde n'est pas vide (perturbation injectee -> ECHEC attendu)
Code de sortie 0 = tout PASS. Ne relance PAS les jobs d'extraction/GRU (A52-A56 *_job.py, heures, dependants des poids GRU) :
ils sont hors perimetre ; seules leurs analyses sur les resultats stockes sont rejouees (voir 'NON COUVERT' dans le rapport)."""
import sys, os, json, subprocess, shutil, tempfile, time, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLD = os.path.join(ROOT, "orphan", "repro_golden")
KEY = "results_margin/orphan/keys/A.pub.json"
ANALYSES = ["a52_an", "a53_an", "a54_an", "a55_an", "a56_an", "a58_an", "a58_t2_an"]
NEEDS = {"a55_an": "results_margin/rl18/gru_0.npz"}  # entrees exclues de l'archive legere : etape ignoree (declaree) si absentes
# (module, fichier de sortie ecrit par le module ou None) : sortie JSON comparee puis restauree ; stdout compare a la reference
REPLAYS = [("a50_t1", "results_margin/orphan/a50_t1.json"), ("a50_t5", None), ("a51_m", "results_margin/orphan/a51_m.json"), ("a58 core", "results_margin/orphan/a58_core.json"), ("a58 mc", "results_margin/orphan/a58_mc.json")]
FULL = [("a50_t2", "results_margin/orphan/a50_t2.json"), ("a50_t3", "results_margin/orphan/a50_t3.json"), ("a58_t2", "results_margin/orphan/a58_t2.json")]
# chiffres de tete tires des addenda 50-56 (ecrits AVANT cette garde, independamment des references capturees)
FACTS = {
 "a50_t1": ["T1 accords: 246 / 246", "T1 divergences: []", "T4 violations: 0"],
 "a50_t5": ["T5 : 246 / 246", "regle A49 rejouee (rapport stock, avec bloc portee 'non declaree') : 246 / 246"],
 "a50_t2": ["jobs 1140", "ok 1140"], "a50_t3": ["'inn': [1000, 1000]", "cli: 20 / 20 erreurs: 0"],
 "a58_an": ["coherence exact(eps=0)==ctl_out: 370 / 370", "H1 k=1 : perdent la fermeture 69 / 104", "H2 cellules 192 accord 192 / 192"], "a58_t2_an": ["P3 : faux positifs controles : 0 / 268", "P2 : gele seul sur D1-D12 : 0 /"],
 "a51_m": ["P1 S0⊆M == certifie S0 : 134 / 134", "P2 : 26800 / 26800", "médiane 0.217 min 0.081 max 0.333"],
 "a52_an": ["P1 reproduction: 134 / 134", "S1 calculés: 117 non calculés (>120 s): 17", "médiane 0.210 ; c1 médiane 0.724", "P6 GRU succès S1 >= 90%: 0/117"],
 "a53_an": ["P1 reproduction: f0 == A52 S0: 67 / 67 | f100 == A52 S1: 67 / 67", "rapport 0.97", "K identique: 42 | gain >= 10 pts: 42 / 42"],
 "a54_an": ["[t0] S1x S1: |Δ|<5 50/50, Δ médian 0.0", "reproduction M identique à A52: 117 / 117", "-0.534"],
 "a55_an": ["Q3 contrôleurs satisfaisant fidélité+couverture (avant ressources): 29/117", "flash médiane +204.8 %", "flash<=pred 10.4%"],
 "a56_an": ["P3 lignes avec point de compromis: 20 / 50", "P1 K non croissant: 50 / 50", "médianes q10 K 4.0 c_H 0.771 Δ_S1 -16.7"]}
def run(mod, cwd=ROOT, timeout=1800):
    env = dict(os.environ, PYTHONPATH=ROOT); t = time.time()
    p = subprocess.run([sys.executable, "-m", f"orphan.{mod.split()[0]}"] + mod.split()[1:], cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + (("\n[stderr]\n" + p.stderr) if p.returncode else ""), time.time() - t
def gold(mod): return os.path.join(GOLD, mod.replace(" ", "_") + ".txt")
def norm(s): return s.replace("\r", "").strip()
def stage_stdout(mod, out, capture):
    facts = [f for f in FACTS.get(mod, []) if f not in out]
    if capture: os.makedirs(GOLD, exist_ok=True); open(gold(mod), "w").write(norm(out) + "\n"); return ("CAPTURED", "reference ecrite" + (f" ; FAITS ABSENTS: {facts}" if facts else ""))
    if not os.path.exists(gold(mod)): return ("FAIL", "pas de reference (lancer --capture apres revue)")
    ref = open(gold(mod)).read()
    if norm(ref) != norm(out):
        a, b = norm(ref).splitlines(), norm(out).splitlines(); d = [(x, y) for x, y in zip(a, b) if x != y][:2] or [("longueur", f"{len(a)} != {len(b)}")]
        return ("FAIL", "sortie != reference : " + " || ".join(f"ref «{x[:90]}» != obtenu «{y[:90]}»" for x, y in d))
    return ("FAIL", f"faits de tete absents: {facts}") if facts else ("PASS", "sortie identique a la reference ; faits de tete presents")
def replay(mod, outfile, capture):
    snap = open(os.path.join(ROOT, outfile), "rb").read() if outfile and os.path.exists(os.path.join(ROOT, outfile)) else None
    rc, out, dt = run(mod)
    st, det = ("FAIL", f"code {rc}") if rc else stage_stdout(mod, out, capture)
    if outfile and snap is not None and not rc:
        new = open(os.path.join(ROOT, outfile), "rb").read()
        same = json.loads(new) == json.loads(snap)
        if not same and not capture: st, det = "FAIL", det + " ; fichier de resultats recalcule != fichier stocke"
        open(os.path.join(ROOT, outfile), "wb").write(snap)  # le stocke reste la reference
    return dict(stage=mod, status=st, detail=det, seconds=round(dt, 1))
def freeze():
    # Le test "golden" re-signe des paquets avec la cle privee de test A, volontairement absente du depot public :
    # sans elle on ne rejoue que la verification des empreintes du perimetre gele (declare PARTIEL dans le detail).
    nokey = not os.path.exists(os.path.join(ROOT, "results_margin/orphan/keys/A.key.json"))
    p = subprocess.run([sys.executable, "-m", "orphan.cli", "freeze-check", "--pubkey", KEY] + (["--no-golden"] if nokey else []), cwd=ROOT, env=dict(os.environ, PYTHONPATH=ROOT), capture_output=True, text=True)
    ok = p.returncode == 0 and '"freeze": "PASS"' in p.stdout
    return dict(stage="freeze-check", status="PASS" if ok else "FAIL", detail=("architecture gelee intacte" + (" (PARTIEL : test golden non rejoue, cle privee de test absente du depot public)" if nokey else "")) if ok else p.stdout[-300:], seconds=0)
def selftest():
    """Garde non vide : on perturbe UNE valeur dans une copie des resultats A54 ; l'analyse doit differer de la reference."""
    tmp = tempfile.mkdtemp(prefix="repro_self_"); res = []
    try:
        dst = os.path.join(tmp, "results_margin", "orphan"); os.makedirs(dst)
        for f in glob.glob(os.path.join(ROOT, "results_margin/orphan/a5[2-6]_*.json")) + [os.path.join(ROOT, "results_margin/orphan/a55_cost.json")]: shutil.copy(f, dst)
        f = os.path.join(dst, "a54_0.json"); d = json.load(open(f)); r = next(x for x in d if isinstance(x["S1x"], dict)); e = r["S1x"]["E1p"]; e["ctl"] = 0.0 if e["ctl"] != 0.0 else 1.0
        json.dump(d, open(f, "w"))
        rc, out, _ = run("a54_an", cwd=tmp)
        st, det = stage_stdout("a54_an", out, False) if not rc else ("FAIL", "erreur")
        res.append(dict(stage="selftest:perturbation A54", status="PASS" if st == "FAIL" else "FAIL", detail="perturbation detectee (ECHEC de la garde attendu et obtenu)" if st == "FAIL" else "perturbation NON detectee : garde vide", seconds=0))
        f2 = os.path.join(dst, "a52_0_S1.json"); d = json.load(open(f2)); r = next(x for x in d if x.get("computed")); r["covH"] = 0.0 if r["covH"] != 0.0 else 1.0; r["K"] += 7; json.dump(d, open(f2, "w"))
        rc, out, _ = run("a52_an", cwd=tmp); st, det = stage_stdout("a52_an", out, False) if not rc else ("FAIL", "erreur")
        res.append(dict(stage="selftest:perturbation A52", status="PASS" if st == "FAIL" else "FAIL", detail="detectee" if st == "FAIL" else "NON detectee", seconds=0))
    finally: shutil.rmtree(tmp, ignore_errors=True)
    return res
NOT_COVERED = ["extraction/GRU (a52_job..a56_job) : heures, dependants des poids GRU stockes ; seules les analyses sur resultats stockes sont rejouees",
               "A32bis : validation materielle (carte Cortex-M4) : non automatisable", "L1 : lecteurs externes : non automatisable",
               "adequation de D aux departs reels du systeme : hors perimetre"]
def main():
    a = sys.argv[1:]; cap = "--capture" in a; res = []
    if "--selftest-only" not in a:
        res.append(freeze())
        for m, o in REPLAYS + (FULL if "--full" in a else []): res.append(replay(m, o, cap))
        for m in ANALYSES:
            if m in NEEDS and not os.path.exists(os.path.join(ROOT, NEEDS[m])): res.append(dict(stage=m, status="SKIPPED", detail="entree absente : " + NEEDS[m], seconds=0)); continue
            rc, out, dt = run(m); st, det = ("FAIL", f"code {rc}") if rc else stage_stdout(m, out, cap); res.append(dict(stage=m, status=st, detail=det, seconds=round(dt, 1)))
    if not cap: res += selftest()
    ok = all(r["status"] in ("PASS", "CAPTURED", "SKIPPED") for r in res); sk = [r["stage"] for r in res if r["status"] == "SKIPPED"]
    rep = dict(verdict=("PASS" + (" (etapes ignorees : %s)" % ", ".join(sk) if sk else "")) if ok else "FAIL", date=time.strftime("%Y-%m-%d %H:%M"), stages=res, not_covered=NOT_COVERED)
    json.dump(rep, open(os.path.join(ROOT, "results_margin/orphan/a57_repro.json"), "w"), indent=1, ensure_ascii=False)
    for r in res: print(f"[{r['status']:8}] {r['stage']:28} {r['seconds']:>6}s  {r['detail'][:150]}")
    print("VERDICT:", rep["verdict"]); print("NON COUVERT:"); [print(" -", x) for x in NOT_COVERED]
    sys.exit(0 if ok else 1)
if __name__ == "__main__": main()
