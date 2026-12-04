/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S0_10_T0_N_STATES 8
#define S0_10_T0_N_OBS 2
#define S0_10_T0_INITIAL 0
static const uint8_t s0_10_t0_CMD[8][2] = {
    {0, 0},
    {1, 1},
    {1, 1},
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {0, 0}
};
static const uint8_t s0_10_t0_NEXT[8][2] = {
    {0, 7},
    {3, 5},
    {6, 2},
    {4, 1},
    {0, 7},
    {6, 2},
    {4, 1},
    {3, 5}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s0_10_t0_initial(void) { return 0u; }
unsigned s0_10_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s0_10_t0_CMD[*state][obs];
    *state = s0_10_t0_NEXT[*state][obs];
    return c;
}
