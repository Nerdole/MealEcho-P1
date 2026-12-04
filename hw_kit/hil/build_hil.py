"""Construit le firmware HIL a partir d'un paquet Orphane, APRES l'avoir verifie. Usage : python build_hil.py <dossier_paquet> [sortie] [cle_publique]"""
import sys, os, json, subprocess, re
bd = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "hil_build")
here = os.path.dirname(os.path.abspath(__file__)); kit = os.path.dirname(here)
os.makedirs(out, exist_ok=True)
pub = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(kit), "results_margin", "orphan", "keys", "A.pub.json")
r = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", bd, "--pubkey", pub], capture_output=True, text=True, cwd=os.path.dirname(kit))
try: v = json.loads(r.stdout)
except Exception: sys.exit("REFUS : sortie du verificateur illisible\n" + r.stdout[:500] + r.stderr[:500])
if v["verdict"] != "PASS" or v["claims"]["authenticity"]["status"] != "VERIFIED": sys.exit("REFUS : paquet non verifie PASS+authentique : %s / %s" % (v["verdict"], v["claims"]["authenticity"]["status"]))
name = json.load(open(os.path.join(bd, "certificate.json")))["name"]; ctrl = json.load(open(os.path.join(bd, "controller.json")))
ns, no = ctrl["n_states"], len(ctrl["obs"]); assert ns < 256 and no < 255
inc = os.path.join(out, "ctrl_defs.h")
open(inc, "w").write('#define PFX %s\n#define CONTROLLER_C "%s"\n#define %s_N_STATES_B %d\n#define %s_N_OBS_B %d\n' % (name, os.path.join(bd, "controller.c"), name, ns, name, no))
CF = ["--target=thumbv7em-none-eabi", "-mcpu=cortex-m4", "-mthumb", "-Os", "-ffreestanding", "-fno-builtin", "-Wall", "-Wextra", "-include", inc, "-I", out]
objs = []
for src in (os.path.join(here, "hil_main.c"), os.path.join(kit, "src", "hw_startup.c")):
    o = os.path.join(out, os.path.basename(src) + ".o"); p = subprocess.run(["clang", *CF, "-c", src, "-o", o], capture_output=True, text=True)
    if p.returncode: sys.exit(p.stderr)
    objs.append(o)
elf = os.path.join(out, "hil.elf"); p = subprocess.run(["ld.lld", "-T", os.path.join(kit, "link.ld"), *objs, "-o", elf], capture_output=True, text=True)
if p.returncode: sys.exit(p.stderr)
print("OK", elf, "paquet", name, "etats", ns, "obs", no)
print(subprocess.run(["llvm-size", elf], capture_output=True, text=True).stdout)
