/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 13 observations. */
#include <stdint.h>
#define B0_7_T0_N_STATES 7
#define B0_7_T0_N_OBS 13
#define B0_7_T0_INITIAL 0
static const uint8_t b0_7_t0_CMD[7][13] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 3},
    {1, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0}
};
static const uint8_t b0_7_t0_NEXT[7][13] = {
    {3, 2, 0, 1, 2, 0, 6, 3, 0, 6, 0, 2, 1},
    {0, 3, 5, 3, 5, 2, 3, 0, 4, 1, 0, 0, 0},
    {0, 4, 0, 4, 3, 4, 4, 2, 5, 1, 0, 0, 0},
    {0, 1, 4, 4, 2, 2, 1, 4, 4, 2, 0, 0, 0},
    {0, 0, 1, 5, 0, 0, 0, 5, 2, 5, 0, 0, 0},
    {0, 0, 0, 4, 1, 1, 1, 5, 3, 0, 0, 0, 0},
    {0, 0, 0, 3, 2, 2, 1, 0, 5, 4, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_7_t0_initial(void) { return 0u; }
unsigned b0_7_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b0_7_t0_CMD[*state][obs];
    *state = b0_7_t0_NEXT[*state][obs];
    return c;
}
