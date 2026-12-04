/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S0_9_T0_N_STATES 8
#define S0_9_T0_N_OBS 2
#define S0_9_T0_INITIAL 0
static const uint8_t s0_9_t0_CMD[8][2] = {
    {0, 0},
    {0, 0},
    {1, 1},
    {1, 1},
    {0, 0},
    {1, 1},
    {1, 1},
    {0, 0}
};
static const uint8_t s0_9_t0_NEXT[8][2] = {
    {4, 0},
    {3, 2},
    {5, 6},
    {3, 2},
    {1, 7},
    {1, 7},
    {4, 0},
    {5, 6}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s0_9_t0_initial(void) { return 0u; }
unsigned s0_9_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s0_9_t0_CMD[*state][obs];
    *state = s0_9_t0_NEXT[*state][obs];
    return c;
}
