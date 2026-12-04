/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 11 observations. */
#include <stdint.h>
#define B4_17_Q25_N_STATES 4
#define B4_17_Q25_N_OBS 11
#define B4_17_Q25_INITIAL 0
static const uint8_t b4_17_q25_CMD[4][11] = {
    {2, 4, 0, 0, 0, 0, 0, 0, 3, 4, 2},
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3},
    {0, 4, 0, 0, 0, 0, 0, 0, 2, 0, 2},
    {2, 0, 0, 0, 0, 0, 0, 0, 1, 0, 2}
};
static const uint8_t b4_17_q25_NEXT[4][11] = {
    {3, 2, 1, 2, 1, 3, 3, 1, 0, 0, 3},
    {3, 2, 2, 0, 2, 1, 1, 3, 0, 0, 1},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 2, 3, 0, 1}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_17_q25_initial(void) { return 0u; }
unsigned b4_17_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b4_17_q25_CMD[*state][obs];
    *state = b4_17_q25_NEXT[*state][obs];
    return c;
}
