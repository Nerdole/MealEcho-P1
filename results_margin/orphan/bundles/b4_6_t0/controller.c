/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 5 etats x 11 observations. */
#include <stdint.h>
#define B4_6_T0_N_STATES 5
#define B4_6_T0_N_OBS 11
#define B4_6_T0_INITIAL 0
static const uint8_t b4_6_t0_CMD[5][11] = {
    {2, 4, 0, 0, 0, 0, 0, 0, 1, 4, 2},
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2},
    {0, 0, 0, 0, 3, 0, 0, 0, 3, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 2, 4, 0}
};
static const uint8_t b4_6_t0_NEXT[5][11] = {
    {1, 2, 1, 3, 1, 1, 4, 1, 4, 4, 1},
    {4, 4, 2, 1, 3, 0, 0, 4, 3, 4, 4},
    {0, 0, 0, 0, 0, 0, 1, 3, 1, 0, 0},
    {0, 0, 3, 0, 0, 2, 0, 3, 2, 0, 0},
    {4, 1, 0, 0, 0, 0, 0, 0, 3, 2, 1}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_6_t0_initial(void) { return 0u; }
unsigned b4_6_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b4_6_t0_CMD[*state][obs];
    *state = b4_6_t0_NEXT[*state][obs];
    return c;
}
