/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 9 observations. */
#include <stdint.h>
#define B1_10_T0_N_STATES 7
#define B1_10_T0_N_OBS 9
#define B1_10_T0_INITIAL 0
static const uint8_t b1_10_t0_CMD[7][9] = {
    {3, 0, 2, 0, 0, 0, 0, 2, 0},
    {3, 0, 2, 3, 2, 0, 0, 1, 3},
    {0, 0, 0, 0, 0, 0, 0, 2, 0},
    {0, 1, 2, 0, 0, 0, 0, 1, 2},
    {2, 0, 2, 4, 3, 0, 1, 1, 0},
    {3, 0, 2, 0, 0, 0, 0, 2, 0},
    {3, 0, 0, 3, 3, 0, 0, 2, 0}
};
static const uint8_t b1_10_t0_NEXT[7][9] = {
    {5, 5, 3, 0, 1, 2, 0, 0, 0},
    {2, 2, 6, 0, 0, 5, 4, 0, 0},
    {1, 0, 3, 0, 0, 0, 2, 0, 0},
    {0, 0, 1, 5, 0, 3, 3, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {1, 0, 4, 0, 3, 3, 6, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b1_10_t0_initial(void) { return 0u; }
unsigned b1_10_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b1_10_t0_CMD[*state][obs];
    *state = b1_10_t0_NEXT[*state][obs];
    return c;
}
