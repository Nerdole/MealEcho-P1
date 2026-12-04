/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 11 observations. */
#include <stdint.h>
#define B0_8_T0_N_STATES 6
#define B0_8_T0_N_OBS 11
#define B0_8_T0_INITIAL 0
static const uint8_t b0_8_t0_CMD[6][11] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {1, 0, 0, 0, 0, 0, 0, 0, 3, 0, 4},
    {2, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0}
};
static const uint8_t b0_8_t0_NEXT[6][11] = {
    {2, 3, 2, 2, 2, 2, 3, 4, 4, 1, 0},
    {0, 1, 5, 1, 1, 1, 5, 2, 0, 0, 0},
    {0, 2, 1, 4, 4, 4, 1, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_8_t0_initial(void) { return 0u; }
unsigned b0_8_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b0_8_t0_CMD[*state][obs];
    *state = b0_8_t0_NEXT[*state][obs];
    return c;
}
