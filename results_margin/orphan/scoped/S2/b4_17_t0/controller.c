/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 11 observations. */
#include <stdint.h>
#define B4_17_T0_N_STATES 6
#define B4_17_T0_N_OBS 11
#define B4_17_T0_INITIAL 0
static const uint8_t b4_17_t0_CMD[6][11] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 3, 4, 2},
    {2, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 1, 1, 3, 3},
    {0, 0, 4, 0, 2, 4, 0, 0, 0, 2, 2},
    {0, 4, 0, 0, 2, 0, 0, 0, 0, 0, 2},
    {0, 4, 4, 0, 0, 0, 0, 0, 2, 0, 0}
};
static const uint8_t b4_17_t0_NEXT[6][11] = {
    {1, 0, 3, 5, 5, 5, 5, 2, 0, 1, 3},
    {5, 5, 0, 3, 0, 0, 5, 0, 0, 4, 0},
    {1, 5, 2, 5, 0, 0, 5, 0, 0, 0, 0},
    {0, 2, 4, 2, 4, 0, 5, 5, 0, 0, 4},
    {0, 1, 5, 3, 0, 2, 3, 4, 3, 0, 5},
    {3, 2, 3, 3, 4, 4, 4, 2, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_17_t0_initial(void) { return 0u; }
unsigned b4_17_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b4_17_t0_CMD[*state][obs];
    *state = b4_17_t0_NEXT[*state][obs];
    return c;
}
