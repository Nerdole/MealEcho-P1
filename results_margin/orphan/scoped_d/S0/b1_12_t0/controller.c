/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 7 observations. */
#include <stdint.h>
#define B1_12_T0_N_STATES 7
#define B1_12_T0_N_OBS 7
#define B1_12_T0_INITIAL 0
static const uint8_t b1_12_t0_CMD[7][7] = {
    {3, 0, 2, 0, 0, 1, 0},
    {4, 4, 2, 0, 0, 2, 0},
    {1, 0, 2, 4, 0, 0, 4},
    {0, 2, 2, 0, 0, 2, 2},
    {3, 0, 0, 3, 0, 2, 0},
    {3, 2, 2, 0, 0, 0, 3},
    {1, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b1_12_t0_NEXT[7][7] = {
    {5, 5, 3, 4, 1, 1, 0},
    {0, 0, 6, 0, 5, 0, 0},
    {0, 0, 1, 0, 6, 5, 0},
    {6, 0, 2, 0, 0, 6, 0},
    {3, 2, 0, 0, 5, 0, 0},
    {4, 0, 0, 0, 4, 0, 0},
    {0, 4, 6, 0, 3, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b1_12_t0_initial(void) { return 0u; }
unsigned b1_12_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 7u) return 0u;
    c = b1_12_t0_CMD[*state][obs];
    *state = b1_12_t0_NEXT[*state][obs];
    return c;
}
