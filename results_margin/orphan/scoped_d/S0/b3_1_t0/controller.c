/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 10 observations. */
#include <stdint.h>
#define B3_1_T0_N_STATES 7
#define B3_1_T0_N_OBS 10
#define B3_1_T0_INITIAL 0
static const uint8_t b3_1_t0_CMD[7][10] = {
    {0, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {2, 0, 1, 0, 0, 0, 2, 0, 3, 4},
    {4, 3, 0, 1, 0, 0, 1, 4, 0, 3},
    {2, 2, 0, 0, 0, 0, 3, 2, 1, 1},
    {4, 0, 0, 1, 4, 0, 0, 4, 2, 0},
    {3, 0, 1, 0, 4, 0, 0, 3, 0, 4},
    {3, 0, 0, 0, 1, 0, 0, 4, 4, 4}
};
static const uint8_t b3_1_t0_NEXT[7][10] = {
    {1, 3, 4, 3, 2, 4, 4, 4, 5, 6},
    {0, 1, 5, 2, 6, 2, 6, 0, 0, 0},
    {0, 5, 0, 1, 1, 1, 2, 0, 0, 0},
    {0, 0, 5, 1, 5, 1, 1, 0, 0, 0},
    {0, 3, 3, 2, 0, 3, 6, 0, 0, 0},
    {0, 4, 0, 0, 0, 5, 0, 0, 0, 0},
    {0, 6, 0, 0, 0, 4, 3, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_1_t0_initial(void) { return 0u; }
unsigned b3_1_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b3_1_t0_CMD[*state][obs];
    *state = b3_1_t0_NEXT[*state][obs];
    return c;
}
