/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 11 observations. */
#include <stdint.h>
#define B0_17_T0_N_STATES 4
#define B0_17_T0_N_OBS 11
#define B0_17_T0_INITIAL 0
static const uint8_t b0_17_t0_CMD[4][11] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 3, 3, 2, 1}
};
static const uint8_t b0_17_t0_NEXT[4][11] = {
    {0, 1, 3, 3, 1, 3, 1, 3, 2, 2, 1},
    {0, 3, 1, 1, 3, 1, 2, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_17_t0_initial(void) { return 0u; }
unsigned b0_17_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b0_17_t0_CMD[*state][obs];
    *state = b0_17_t0_NEXT[*state][obs];
    return c;
}
