/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 14 observations. */
#include <stdint.h>
#define B3_7_T0_N_STATES 6
#define B3_7_T0_N_OBS 14
#define B3_7_T0_INITIAL 0
static const uint8_t b3_7_t0_CMD[6][14] = {
    {0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 3, 0},
    {0, 0, 0, 0, 0, 4, 0, 0, 0, 1, 1, 0, 2, 0},
    {0, 0, 0, 1, 0, 0, 0, 0, 0, 4, 0, 0, 4, 0},
    {0, 0, 0, 1, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0},
    {0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0},
    {0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0}
};
static const uint8_t b3_7_t0_NEXT[6][14] = {
    {1, 3, 4, 4, 0, 5, 4, 4, 1, 0, 0, 0, 0, 2},
    {0, 5, 4, 1, 5, 0, 2, 3, 2, 0, 0, 0, 0, 0},
    {0, 1, 5, 3, 2, 2, 5, 2, 3, 0, 0, 0, 0, 0},
    {0, 0, 0, 1, 2, 0, 0, 2, 2, 0, 0, 0, 0, 0},
    {0, 0, 2, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 0},
    {0, 0, 0, 2, 2, 0, 1, 2, 2, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_7_t0_initial(void) { return 0u; }
unsigned b3_7_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 14u) return 0u;
    c = b3_7_t0_CMD[*state][obs];
    *state = b3_7_t0_NEXT[*state][obs];
    return c;
}
