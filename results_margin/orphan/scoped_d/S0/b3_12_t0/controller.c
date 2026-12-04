/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 7 observations. */
#include <stdint.h>
#define B3_12_T0_N_STATES 4
#define B3_12_T0_N_OBS 7
#define B3_12_T0_INITIAL 0
static const uint8_t b3_12_t0_CMD[4][7] = {
    {0, 0, 0, 0, 0, 0, 0},
    {0, 2, 0, 0, 2, 0, 4},
    {0, 0, 0, 0, 0, 2, 0},
    {0, 0, 0, 0, 4, 1, 4}
};
static const uint8_t b3_12_t0_NEXT[4][7] = {
    {2, 1, 0, 0, 0, 3, 0},
    {0, 0, 1, 2, 0, 2, 0},
    {0, 2, 0, 0, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_12_t0_initial(void) { return 0u; }
unsigned b3_12_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 7u) return 0u;
    c = b3_12_t0_CMD[*state][obs];
    *state = b3_12_t0_NEXT[*state][obs];
    return c;
}
