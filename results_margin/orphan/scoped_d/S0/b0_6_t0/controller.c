/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 11 observations. */
#include <stdint.h>
#define B0_6_T0_N_STATES 3
#define B0_6_T0_N_OBS 11
#define B0_6_T0_INITIAL 0
static const uint8_t b0_6_t0_CMD[3][11] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0},
    {4, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0}
};
static const uint8_t b0_6_t0_NEXT[3][11] = {
    {2, 1, 0, 0, 0, 0, 2, 1, 0, 1, 0},
    {0, 0, 2, 1, 1, 2, 1, 2, 0, 0, 0},
    {0, 2, 1, 2, 2, 1, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_6_t0_initial(void) { return 0u; }
unsigned b0_6_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b0_6_t0_CMD[*state][obs];
    *state = b0_6_t0_NEXT[*state][obs];
    return c;
}
