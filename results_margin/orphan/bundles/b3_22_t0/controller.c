/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 14 observations. */
#include <stdint.h>
#define B3_22_T0_N_STATES 3
#define B3_22_T0_N_OBS 14
#define B3_22_T0_INITIAL 0
static const uint8_t b3_22_t0_CMD[3][14] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 3, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0}
};
static const uint8_t b3_22_t0_NEXT[3][14] = {
    {2, 2, 2, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0},
    {0, 0, 1, 2, 1, 1, 1, 2, 2, 0, 0, 0, 0, 0},
    {0, 1, 0, 1, 2, 2, 2, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_22_t0_initial(void) { return 0u; }
unsigned b3_22_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 14u) return 0u;
    c = b3_22_t0_CMD[*state][obs];
    *state = b3_22_t0_NEXT[*state][obs];
    return c;
}
