/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 11 observations. */
#include <stdint.h>
#define B0_8_Q25_N_STATES 4
#define B0_8_Q25_N_OBS 11
#define B0_8_Q25_INITIAL 0
static const uint8_t b0_8_q25_CMD[4][11] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1},
    {3, 0, 0, 0, 0, 0, 0, 2, 0, 3, 0},
    {0, 0, 0, 0, 0, 0, 0, 4, 2, 0, 2},
    {3, 0, 4, 0, 0, 0, 0, 1, 0, 1, 4}
};
static const uint8_t b0_8_q25_NEXT[4][11] = {
    {0, 1, 2, 2, 3, 2, 3, 0, 2, 3, 1},
    {0, 3, 3, 3, 1, 3, 2, 1, 0, 0, 0},
    {0, 2, 1, 1, 2, 1, 1, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_8_q25_initial(void) { return 0u; }
unsigned b0_8_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b0_8_q25_CMD[*state][obs];
    *state = b0_8_q25_NEXT[*state][obs];
    return c;
}
