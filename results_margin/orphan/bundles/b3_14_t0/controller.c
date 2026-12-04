/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 8 observations. */
#include <stdint.h>
#define B3_14_T0_N_STATES 4
#define B3_14_T0_N_OBS 8
#define B3_14_T0_INITIAL 0
static const uint8_t b3_14_t0_CMD[4][8] = {
    {0, 0, 0, 1, 0, 0, 2, 0},
    {2, 0, 0, 0, 0, 0, 1, 0},
    {0, 0, 1, 0, 0, 0, 0, 0},
    {0, 0, 1, 1, 0, 3, 1, 0}
};
static const uint8_t b3_14_t0_NEXT[4][8] = {
    {0, 2, 3, 1, 0, 2, 0, 1},
    {0, 1, 2, 1, 1, 3, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_14_t0_initial(void) { return 0u; }
unsigned b3_14_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 8u) return 0u;
    c = b3_14_t0_CMD[*state][obs];
    *state = b3_14_t0_NEXT[*state][obs];
    return c;
}
