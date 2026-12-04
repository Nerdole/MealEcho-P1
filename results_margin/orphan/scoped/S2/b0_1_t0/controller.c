/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 10 observations. */
#include <stdint.h>
#define B0_1_T0_N_STATES 7
#define B0_1_T0_N_OBS 10
#define B0_1_T0_INITIAL 0
static const uint8_t b0_1_t0_CMD[7][10] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {1, 0, 0, 0, 0, 0, 0, 4, 3, 2},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3},
    {2, 0, 0, 0, 0, 4, 4, 4, 1, 0},
    {0, 0, 0, 0, 0, 0, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 2, 0, 0, 0}
};
static const uint8_t b0_1_t0_NEXT[7][10] = {
    {3, 2, 0, 0, 5, 3, 5, 1, 2, 0},
    {0, 3, 2, 2, 0, 2, 6, 0, 0, 0},
    {0, 6, 3, 3, 1, 4, 1, 0, 0, 0},
    {0, 1, 1, 1, 2, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_1_t0_initial(void) { return 0u; }
unsigned b0_1_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b0_1_t0_CMD[*state][obs];
    *state = b0_1_t0_NEXT[*state][obs];
    return c;
}
