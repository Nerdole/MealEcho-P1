#include "fsm_manual.h"
uint16_t g_state;
uint8_t fsm_entry(uint8_t f, uint8_t l, uint8_t r, int8_t fw, int8_t rg) { return fsm_step(&g_state, f, l, r, fw, rg); }
