/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S2_10_T0_N_STATES 8
#define S2_10_T0_N_OBS 2
#define S2_10_T0_INITIAL 0
static const uint8_t s2_10_t0_CMD[8][2] = {
    {0, 0},
    {0, 0},
    {1, 1},
    {1, 1},
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1}
};
static const uint8_t s2_10_t0_NEXT[8][2] = {
    {0, 1},
    {6, 4},
    {6, 4},
    {0, 1},
    {5, 7},
    {3, 2},
    {3, 2},
    {5, 7}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s2_10_t0_initial(void) { return 0u; }
unsigned s2_10_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s2_10_t0_CMD[*state][obs];
    *state = s2_10_t0_NEXT[*state][obs];
    return c;
}
