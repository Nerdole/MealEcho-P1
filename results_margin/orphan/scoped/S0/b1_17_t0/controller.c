/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 11 observations. */
#include <stdint.h>
#define B1_17_T0_N_STATES 7
#define B1_17_T0_N_OBS 11
#define B1_17_T0_INITIAL 0
static const uint8_t b1_17_t0_CMD[7][11] = {
    {0, 0, 2, 0, 0, 0, 0, 0, 1, 0, 3},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3},
    {3, 3, 0, 0, 0, 0, 0, 0, 2, 2, 0},
    {1, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 4, 0, 0, 0, 0, 4, 0},
    {1, 4, 0, 2, 4, 0, 0, 0, 3, 0, 4}
};
static const uint8_t b1_17_t0_NEXT[7][11] = {
    {1, 2, 3, 4, 0, 4, 6, 1, 6, 3, 1},
    {0, 5, 3, 3, 5, 6, 0, 3, 6, 0, 2},
    {0, 0, 2, 2, 6, 2, 0, 5, 5, 0, 0},
    {0, 4, 1, 3, 4, 6, 2, 0, 2, 0, 0},
    {0, 0, 0, 0, 0, 6, 4, 4, 5, 0, 0},
    {0, 0, 0, 0, 0, 5, 2, 5, 0, 0, 0},
    {0, 0, 0, 0, 0, 1, 1, 4, 4, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b1_17_t0_initial(void) { return 0u; }
unsigned b1_17_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b1_17_t0_CMD[*state][obs];
    *state = b1_17_t0_NEXT[*state][obs];
    return c;
}
