/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 13 observations. */
#include <stdint.h>
#define B0_22_T0_N_STATES 6
#define B0_22_T0_N_OBS 13
#define B0_22_T0_INITIAL 0
static const uint8_t b0_22_t0_CMD[6][13] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 4, 1, 4},
    {3, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0}
};
static const uint8_t b0_22_t0_NEXT[6][13] = {
    {0, 0, 2, 2, 5, 1, 3, 2, 1, 5, 3, 1, 2},
    {0, 1, 5, 3, 3, 5, 5, 3, 2, 2, 0, 0, 0},
    {0, 5, 1, 1, 1, 1, 1, 2, 0, 5, 0, 0, 0},
    {0, 3, 1, 2, 2, 0, 0, 0, 4, 0, 0, 0, 0},
    {0, 0, 0, 0, 3, 0, 1, 4, 4, 3, 0, 0, 0},
    {0, 5, 0, 0, 0, 4, 2, 1, 4, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_22_t0_initial(void) { return 0u; }
unsigned b0_22_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b0_22_t0_CMD[*state][obs];
    *state = b0_22_t0_NEXT[*state][obs];
    return c;
}
