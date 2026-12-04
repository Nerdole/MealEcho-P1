"""Addendum 55 : cout (mesure : taille ELF ; modelise : borne A32). usage: python -m orphan.a55_cost"""
import glob, json, os, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
from .verify.heavy import build_controller
from .compilation.c import generate_c
from .target.cortexm import build, sizes
from .target import timing
OUT = "results_margin/orphan/a55_cost.json"
def one(job):
    pop, d = job; cd = json.load(open(d + "/controller.json")); ctrl = build_controller(cd); wd = tempfile.mkdtemp(); rec = dict(pop=pop, name=os.path.basename(d.rstrip("/")), K=cd["n_states"], O=len(cd["obs"]), ndet=len(cd["determined"]))
    try:
        res, err = build(generate_c(ctrl, "orphan_ctrl"), "orphan_ctrl", wd)
        if res is None: rec["error"] = err[:200]; return rec
        sz = sizes(res[0]); rec.update(text=sz.get(".text", 0), rodata=sz.get(".rodata", 0), flash=sz.get(".text", 0) + sz.get(".rodata", 0), ram=sz.get(".data", 0) + sz.get(".bss", 0), pred=2 * rec["K"] * rec["O"] + 48)
        for k, w in (("w0", 0), ("w5", 5)):
            try: rec["wcet_" + k] = timing.model(res[1], "orphan_ctrl_step", w)["bound"]
            except Exception as e: rec["wcet_" + k] = None; rec["wcet_err"] = f"{type(e).__name__}: {str(e)[:80]}"
    finally: shutil.rmtree(wd, ignore_errors=True)
    return rec
if __name__ == "__main__":
    J = [("S0x", d) for d in sorted(glob.glob("results_margin/orphan/bundles/b*"))] + [("S1x", d) for d in sorted(glob.glob("results_margin/orphan/a55_s1x/b*"))] + [("seqmem2", d) for d in sorted(glob.glob("results_margin/orphan/bundles_seq/*"))]
    print("jobs", len(J), flush=True)
    with ThreadPoolExecutor(2) as ex: R = list(ex.map(one, J))
    json.dump(R, open(OUT, "w")); print("ok", len(R), "erreurs", sum("error" in r for r in R), "sans wcet", sum(r.get("wcet_w0") is None for r in R))
