#include <stdint.h>
#ifndef HW_REPS
#define HW_REPS 64
#endif
#define EMPTY_REPS 1024
#define N_CFG 4
#define N_CTRL 12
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
