"""Addendum 45 (A32bis) : analyse d'un releve materiel. usage: python -m orphan.hw.analyze_hw KITDIR hw_results.bin [OUT.json]
Critere principal (pre-enregistre) : pour chaque controleur et chaque configuration PRIMAIRE (ART off, W=0 et W=5) :
    D = step_max - empty_min   (cycles bruts mesures, differentiel avec la fonction vide)
    D <= C_modele_step(W) - C_modele_vide(W)
Integrite (sinon NON CONCLUANT) : magic/end_magic/done, ACR relu = latence et bits ART demandes, empty_min > 0, 0 ecart fonctionnel, tous les controleurs et toutes les entrees mesures."""
import sys, json, struct
def parse(buf, nc, ng):
    w = struct.unpack(f"<{len(buf) // 4}I", buf); i = 0; h = dict(magic=w[0], version=w[1], n_ctrl=w[2], n_cfg=w[3], reps=w[4], done=w[5]); i = 6
    acr = list(w[i:i + ng]); i += ng; emin = list(w[i:i + ng]); i += ng; emax = list(w[i:i + ng]); i += ng; r = []
    for g in range(ng):
        row = []
        for c in range(nc): row.append(dict(zip(("step_max", "step_min", "argmax_k", "argmax_o", "mismatch", "ninputs"), w[i:i + 6]))); i += 6
        r.append(row)
    return h, acr, emin, emax, r, w[i]
def analyze(kit, binpath):
    sel = json.load(open(f"{kit}/selection.json")); ctr = sel["controllers"]; cfgs = sel["configs"]; nc = len(ctr); ng = len(cfgs); buf = open(binpath, "rb").read()
    out = dict(integrity=[], primary_violations=[], secondary_violations=[], per_config={}, n_controllers=nc, reps=sel["reps"])
    if len(buf) < sel["layout"]["results_size_bytes"]: out["integrity"].append("releve trop court"); out["verdict"] = "NON CONCLUANT"; return out
    h, acr, emin, emax, r, endm = parse(buf[:sel["layout"]["results_size_bytes"]], nc, ng)
    if h["magic"] != 0xA32B0001 or endm != 0xA32B0E0D or h["done"] != 1: out["integrity"].append("magic/end_magic/done incorrects (mesure non terminee ?)")
    if h["n_ctrl"] != nc or h["n_cfg"] != ng: out["integrity"].append("nombre de controleurs/configurations incoherent")
    for g, cf in enumerate(cfgs):
        want_art = 0x700 if cf["art"] else 0
        if (acr[g] & 0xF) != cf["latency"] or (acr[g] & 0x700) != want_art: out["integrity"].append(f"{cf['name']}: ACR relu {acr[g]:#x} != latence {cf['latency']} / ART {cf['art']}")
        if emin[g] == 0: out["integrity"].append(f"{cf['name']}: empty_min = 0 (CYCCNT ne compte pas ?)")
        for c, m in enumerate(ctr):
            e = r[g][c]
            if e["mismatch"]: out["integrity"].append(f"{cf['name']}/{m['name']}: {e['mismatch']} ecart(s) fonctionnel(s)")
            if e["ninputs"] != m["n_states"] * m["n_inputs_per_state"]: out["integrity"].append(f"{cf['name']}/{m['name']}: entrees mesurees {e['ninputs']} != attendues")
    for g, cf in enumerate(cfgs):
        W = f"W{cf['latency']}"; rows = []
        for c, m in enumerate(ctr):
            e = r[g][c]; D = e["step_max"] - emin[g]; model = m["bound"][W] - sel["empty_bound"][W]; ok = D <= model
            rows.append(dict(name=m["name"], D=D, model_diff=model, ratio=round(D / model, 3) if model else None, margin=model - D, argmax=[e["argmax_k"], e["argmax_o"]], raw_min=e["step_min"], raw_max=e["step_max"], ok=ok))
            if not ok: (out["primary_violations"] if cf["primary"] else out["secondary_violations"]).append(dict(config=cf["name"], **rows[-1]))
        out["per_config"][cf["name"]] = dict(primary=cf["primary"], empty_min=emin[g], empty_max=emax[g], rows=rows, max_ratio=max(x["ratio"] for x in rows if x["ratio"] is not None), median_ratio=sorted(x["ratio"] for x in rows if x["ratio"] is not None)[len(rows) // 2])
    if out["integrity"]: out["verdict"] = "NON CONCLUANT"
    elif out["primary_violations"]: out["verdict"] = "REFUTE (configuration primaire)"
    elif out["secondary_violations"]: out["verdict"] = "NON REFUTE en primaire ; REFUTE avec ART active"
    else: out["verdict"] = "NON REFUTE"
    return out
if __name__ == "__main__":
    o = analyze(sys.argv[1], sys.argv[2]); json.dump(o, open(sys.argv[3] if len(sys.argv) > 3 else "a45_analysis.json", "w"), indent=1)
    print(o["verdict"]); [print(" integrite:", x) for x in o["integrity"][:8]]; [print(" violation:", x) for x in (o["primary_violations"] + o["secondary_violations"])[:8]]
    for k, v in o["per_config"].items(): print(f" {k}: empty_min {v['empty_min']}, ratio median {v['median_ratio']}, max {v['max_ratio']}")
