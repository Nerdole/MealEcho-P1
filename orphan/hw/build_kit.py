"""Addendum 45 (A32bis) : construit le kit de mesure materielle (firmware STM32F4 / Cortex-M4, compteur DWT CYCCNT).
usage: python -m orphan.hw.build_kit OUTDIR [REPS]    (REPS=64 par defaut ; un build de fumee peut utiliser 2)"""
import sys, os, json, glob, subprocess, tempfile, shutil
from ..compilation.c import generate_c
from ..target.cortexm import build, CFLAGS
from ..target import timing
from ..verify.heavy import build_controller
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CONFIGS = [dict(name="W0_ART_off", latency=0, art=0, primary=True), dict(name="W5_ART_off", latency=5, art=0, primary=True),
           dict(name="W0_ART_on", latency=0, art=1, primary=False), dict(name="W5_ART_on", latency=5, art=1, primary=False)]
def candidates():
    out = []
    for d in sorted(glob.glob(f"{ROOT}/results_margin/orphan/bundles/*") + glob.glob(f"{ROOT}/results_margin/orphan/bundles_seq/*")):
        if os.path.exists(d + "/controller.json"): out.append(d)
    return out
def w0_bound(d):
    cd = json.load(open(d + "/controller.json")); name = json.load(open(d + "/certificate.json"))["name"]
    res, err = build(generate_c(build_controller(cd), name), name, tempfile.mkdtemp())
    return timing.model(res[1], name + "_step", 0)["bound"], name
def select():
    """Regle deterministe (pre-enregistree) : les 206 bundles geles tries par (borne W=0, nom) ; 10 indices round(i*(n-1)/9) ; plus taxi_B_200 et taxi_A_300."""
    c = []
    for d in candidates():
        try: b, n = w0_bound(d); c.append((b, n, d))
        except Exception: pass
    c.sort(key=lambda x: (x[0], x[1])); n = len(c); idx = [round(i * (n - 1) / 9) for i in range(10)]
    sel = [c[i] for i in sorted(set(idx))]
    for t in ("taxi_B_200", "taxi_A_300"): sel.append((None, t, f"{ROOT}/results_margin/taxi/bundles/{t}"))
    return sel, n
HARNESS = r'''#include <stdint.h>
#ifndef HW_REPS
#define HW_REPS %(reps)d
#endif
#define EMPTY_REPS 1024
#define N_CFG %(ncfg)d
#define N_CTRL %(nctrl)d
#define REG(a) (*(volatile uint32_t *)(a))
#define DEMCR REG(0xE000EDFCu)
#define DWT_CTRL REG(0xE0001000u)
#define DWT_CYC REG(0xE0001004u)
#define FLASH_ACR REG(0x40023C00u)
typedef unsigned (*step_fn)(unsigned *, unsigned);
struct ctrl_desc { step_fn f; uint32_t n_states; uint32_t n_inputs; const uint16_t *exp_cmd; const uint16_t *exp_nxt; };
extern const struct ctrl_desc hw_ctrls[N_CTRL];
extern const uint32_t hw_cfg_latency[N_CFG]; extern const uint32_t hw_cfg_art[N_CFG];
extern unsigned hw_empty_step(unsigned *s, unsigned o);
struct rec { uint32_t step_max, step_min, argmax_k, argmax_o, mismatch, ninputs; };
struct hw_results_t { uint32_t magic, version, n_ctrl, n_cfg, reps, done; uint32_t acr_readback[N_CFG]; uint32_t empty_min[N_CFG], empty_max[N_CFG]; struct rec r[N_CFG][N_CTRL]; uint32_t end_magic; };
volatile struct hw_results_t hw_results;
static void set_flash(uint32_t lat, uint32_t art) {
    uint32_t n = 0; FLASH_ACR = lat; while ((FLASH_ACR & 0xFu) != lat && ++n < 100000u) { }
    FLASH_ACR = lat | (1u << 11) | (1u << 12); FLASH_ACR = lat;
    if (art) FLASH_ACR = lat | (1u << 8) | (1u << 9) | (1u << 10);
}
int main(void) {
    __asm volatile("cpsid i");
    DEMCR |= (1u << 24); DWT_CYC = 0; DWT_CTRL |= 1u;
    hw_results.version = 1; hw_results.n_ctrl = N_CTRL; hw_results.n_cfg = N_CFG; hw_results.reps = HW_REPS;
    for (uint32_t g = 0; g < N_CFG; g++) {
        set_flash(hw_cfg_latency[g], hw_cfg_art[g]); hw_results.acr_readback[g] = FLASH_ACR;
        uint32_t emin = 0xFFFFFFFFu, emax = 0;
        for (uint32_t r = 0; r < EMPTY_REPS; r++) { unsigned st = 0; uint32_t t0 = DWT_CYC; (void)hw_empty_step(&st, 0); uint32_t t1 = DWT_CYC; uint32_t dt = t1 - t0; if (dt < emin) emin = dt; if (dt > emax) emax = dt; }
        hw_results.empty_min[g] = emin; hw_results.empty_max[g] = emax;
        for (uint32_t i = 0; i < N_CTRL; i++) {
            const struct ctrl_desc *c = &hw_ctrls[i]; uint32_t smax = 0, smin = 0xFFFFFFFFu, ak = 0, ao = 0, mism = 0, ni = 0;
            for (uint32_t k = 0; k < c->n_states; k++) for (uint32_t o = 0; o < c->n_inputs; o++) {
                ni++;
                for (uint32_t r = 0; r < HW_REPS; r++) {
                    unsigned st = k; uint32_t t0 = DWT_CYC; unsigned cmd = c->f(&st, o); uint32_t t1 = DWT_CYC; uint32_t dt = t1 - t0;
                    if (dt > smax) { smax = dt; ak = k; ao = o; } if (dt < smin) smin = dt;
                    if (r == 0 && (cmd != c->exp_cmd[k * c->n_inputs + o] || st != c->exp_nxt[k * c->n_inputs + o])) mism++;
                }
            }
            hw_results.r[g][i].step_max = smax; hw_results.r[g][i].step_min = smin; hw_results.r[g][i].argmax_k = ak; hw_results.r[g][i].argmax_o = ao; hw_results.r[g][i].mismatch = mism; hw_results.r[g][i].ninputs = ni;
        }
    }
    hw_results.end_magic = 0xA32B0E0Du; hw_results.done = 1; hw_results.magic = 0xA32B0001u;
    for (;;) { }
}
'''
EMPTY = "unsigned hw_empty_step(unsigned *s, unsigned o) { (void)s; (void)o; return 0u; }\n"
STARTUP = r'''#include <stdint.h>
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack; extern int main(void);
void Default_Handler(void) { for (;;) { } }
void Reset_Handler(void) { uint32_t *s = &_sidata, *d = &_sdata; while (d < &_edata) *d++ = *s++; for (d = &_sbss; d < &_ebss; d++) *d = 0; main(); for (;;) { } }
__attribute__((section(".isr_vector"), used)) const void *const hw_vectors[16] = { &_estack, Reset_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler, Default_Handler, 0, 0, 0, 0, Default_Handler, Default_Handler, 0, Default_Handler, Default_Handler };
'''
LD = '''ENTRY(Reset_Handler)
MEMORY { FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 512K  RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 128K }
_estack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS {
  .isr_vector : { KEEP(*(.isr_vector)) } > FLASH
  .text : { *(.text*) } > FLASH
  .rodata : { *(.rodata*) } > FLASH
  _sidata = LOADADDR(.data);
  .data : { _sdata = .; *(.data*) _edata = .; } > RAM AT > FLASH
  .bss : { _sbss = .; *(.bss*) *(COMMON) _ebss = .; } > RAM
  /DISCARD/ : { *(.ARM.exidx*) *(.comment) }
}
'''
def main(outdir, reps=64):
    os.makedirs(outdir, exist_ok=True); src = f"{outdir}/src"; os.makedirs(src, exist_ok=True); sel, ncand = select(); names = []; data = ['#include <stdint.h>', 'struct ctrl_desc { unsigned (*f)(unsigned *, unsigned); uint32_t n_states; uint32_t n_inputs; const uint16_t *exp_cmd; const uint16_t *exp_nxt; };']; tab = []; meta = []
    for b, name, d in sel:
        cd = json.load(open(d + "/controller.json")); c = build_controller(cd); nm = json.load(open(d + "/certificate.json"))["name"]; open(f"{src}/{nm}.c", "w").write(generate_c(c, nm))
        N = c.n_states; O = len(c.obs_ids); nin = O + 3
        cmd = [c.cmd[(k, o)] if o < O else 0 for k in range(N) for o in range(nin)]; nxt = [c.nxt[(k, o)] if o < O else k for k in range(N) for o in range(nin)]
        data.append(f"extern unsigned {nm}_step(unsigned *, unsigned);"); data.append(f"static const uint16_t {nm}_ec[{N * nin}] = {{{','.join(map(str, cmd))}}};"); data.append(f"static const uint16_t {nm}_en[{N * nin}] = {{{','.join(map(str, nxt))}}};")
        tab.append(f"    {{ {nm}_step, {N}, {nin}, {nm}_ec, {nm}_en }}"); names.append(nm); meta.append(dict(name=nm, bundle=os.path.relpath(d, ROOT), n_states=N, n_obs=O, n_inputs_per_state=nin, model_w0_standalone=b))
    data.append(f"const struct ctrl_desc hw_ctrls[{len(names)}] = {{\n" + ",\n".join(tab) + "\n};"); data.append("const uint32_t hw_cfg_latency[%d] = {%s};" % (len(CONFIGS), ",".join(str(c["latency"]) for c in CONFIGS))); data.append("const uint32_t hw_cfg_art[%d] = {%s};" % (len(CONFIGS), ",".join(str(c["art"]) for c in CONFIGS)))
    open(f"{src}/hw_data.c", "w").write("\n".join(data) + "\n"); open(f"{src}/hw_harness.c", "w").write(HARNESS % dict(reps=reps, ncfg=len(CONFIGS), nctrl=len(names))); open(f"{src}/hw_empty.c", "w").write(EMPTY); open(f"{src}/hw_startup.c", "w").write(STARTUP); open(f"{outdir}/link.ld", "w").write(LD)
    objs = []
    for f in sorted(glob.glob(f"{src}/*.c")):
        o = f[:-2] + ".o"; r = subprocess.run(["clang", *CFLAGS, "-c", f, "-o", o], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"compilation {f}: {r.stderr[:600]}")
        objs.append(o)
    elf = f"{outdir}/firmware.elf"; r = subprocess.run(["ld.lld", "-T", f"{outdir}/link.ld", *objs, "-o", elf, "--gc-sections"], capture_output=True, text=True)
    if r.returncode: raise SystemExit("edition de liens: " + r.stderr[:600])
    subprocess.run(["llvm-objcopy", "-O", "binary", elf, f"{outdir}/firmware.bin"], check=True); subprocess.run(["llvm-objcopy", "-O", "ihex", elf, f"{outdir}/firmware.hex"], check=True)
    syms = {l.split()[-1]: int(l.split()[0], 16) for l in subprocess.run(["llvm-nm", elf], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3}
    for m in meta:
        m["bound"] = {f"W{w}": timing.model(elf, m["name"] + "_step", w)["bound"] for w in (0, 5)}
    empty = {f"W{w}": timing.model(elf, "hw_empty_step", w)["bound"] for w in (0, 5)}
    sel_json = dict(rule="206 bundles gelés triés par (borne W=0, nom) ; indices round(i*(n-1)/9), i=0..9 ; + taxi_B_200 + taxi_A_300", n_candidates=ncand, reps=reps, configs=CONFIGS, controllers=meta, empty_bound=empty, cflags=CFLAGS,
                    layout=dict(results_symbol_addr=syms["hw_results"], results_size_bytes=4 * (6 + 3 * len(CONFIGS) + 6 * len(CONFIGS) * len(names) + 1), n_ctrl=len(names), n_cfg=len(CONFIGS)))
    json.dump(sel_json, open(f"{outdir}/selection.json", "w"), indent=1); print(json.dumps(dict(controllers=len(names), flash_bytes=os.path.getsize(f"{outdir}/firmware.bin"), results_addr=hex(syms["hw_results"]), empty=empty)))
if __name__ == "__main__": main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 64)
