/* Manual FSM (spec: fsm_manual_spec.md). commands: 0=AVANCER 1=GAUCHE 2=DROITE 3=ATTENDRE.
   state packed in uint16: bit15 = INITIALISED, bits0-1 rel, bits2-3 fw(0,1=+1,2=-1), bits4-5 rg, bits6-7 dt. Initial state = 0 (not initialised). */
#include <stdint.h>
static inline uint8_t fsm_step(uint16_t *st, uint8_t f, uint8_t l, uint8_t r, int8_t fw0, int8_t rg0) {
  uint8_t rel, fw, rg, dt;
  if (!(*st & 0x8000)) { rel = 0; dt = 0; fw = fw0 == 1 ? 1 : fw0 == -1 ? 2 : 0; rg = rg0 == 1 ? 1 : rg0 == -1 ? 2 : 0; }
  else { rel = *st & 3; fw = (*st >> 2) & 3; rg = (*st >> 4) & 3; dt = (*st >> 6) & 3; }
  uint8_t D = (fw == 1 ? 1 : 0) | (rg == 1 ? 2 : 0) | (fw == 2 ? 4 : 0) | (rg == 2 ? 8 : 0);   /* bit d set if direction d desired */
  uint8_t cmd, nrel = rel, ndt = 0;
  if (dt > 0 && !f) { cmd = 0; ndt = dt - 1; }
  else if (!D) { if (!f) cmd = 0; else { cmd = 2; nrel = (rel + 1) & 3; } }
  else if (D & (1 << rel)) {
    if (!f) cmd = 0;
    else {
      uint8_t o = D & ~(1 << rel);
      if (o) { uint8_t d = o & 1 ? 0 : o & 2 ? 1 : o & 4 ? 2 : 3; uint8_t k = (d - rel) & 3; if (k == 3) { cmd = 1; nrel = (rel - 1) & 3; } else { cmd = 2; nrel = (rel + 1) & 3; } }
      else if (!r) { cmd = 2; nrel = (rel + 1) & 3; ndt = 2; }
      else if (!l) { cmd = 1; nrel = (rel - 1) & 3; ndt = 2; }
      else { cmd = 2; nrel = (rel + 1) & 3; }
    }
  } else {
    uint8_t best = 0, bd = 9;
    for (uint8_t d = 0; d < 4; d++) if (D & (1 << d)) { uint8_t a = (d - rel) & 3, b = (rel - d) & 3, m = a < b ? a : b; if (m < bd) { bd = m; best = d; } }
    uint8_t k = (best - rel) & 3; if (k == 3) { cmd = 1; nrel = (rel - 1) & 3; } else { cmd = 2; nrel = (rel + 1) & 3; }
  }
  *st = 0x8000 | nrel | (fw << 2) | (rg << 4) | (ndt << 6);
  return cmd;
}
