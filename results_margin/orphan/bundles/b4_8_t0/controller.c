/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 11 observations. */
#include <stdint.h>
#define B4_8_T0_N_STATES 7
#define B4_8_T0_N_OBS 11
#define B4_8_T0_INITIAL 0
static const uint8_t b4_8_t0_CMD[7][11] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0},
    {2, 4, 0, 0, 4, 0, 0, 3, 3, 2, 0},
    {0, 0, 0, 0, 0, 0, 0, 1, 3, 0, 1},
    {0, 0, 0, 0, 0, 4, 2, 4, 2, 0, 4},
    {1, 4, 0, 0, 0, 0, 0, 0, 3, 0, 0},
    {3, 0, 0, 1, 0, 0, 0, 2, 4, 3, 2},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b4_8_t0_NEXT[7][11] = {
    {1, 6, 6, 0, 0, 0, 3, 1, 1, 1, 0},
    {2, 4, 1, 6, 0, 1, 5, 6, 0, 3, 0},
    {3, 2, 2, 6, 6, 2, 2, 0, 0, 0, 0},
    {0, 0, 0, 0, 2, 0, 0, 0, 0, 5, 0},
    {0, 2, 4, 5, 2, 2, 6, 0, 0, 0, 0},
    {0, 4, 2, 0, 5, 4, 0, 0, 0, 0, 0},
    {0, 0, 0, 3, 1, 1, 0, 4, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_8_t0_initial(void) { return 0u; }
unsigned b4_8_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b4_8_t0_CMD[*state][obs];
    *state = b4_8_t0_NEXT[*state][obs];
    return c;
}
