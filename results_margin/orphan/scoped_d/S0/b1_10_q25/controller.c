/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 9 observations. */
#include <stdint.h>
#define B1_10_Q25_N_STATES 3
#define B1_10_Q25_N_OBS 9
#define B1_10_Q25_INITIAL 0
static const uint8_t b1_10_q25_CMD[3][9] = {
    {0, 0, 0, 0, 0, 0, 0, 1, 0},
    {3, 0, 3, 0, 0, 0, 0, 2, 0},
    {3, 0, 2, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b1_10_q25_NEXT[3][9] = {
    {2, 2, 0, 0, 0, 0, 0, 1, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {1, 0, 2, 2, 2, 2, 1, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b1_10_q25_initial(void) { return 0u; }
unsigned b1_10_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b1_10_q25_CMD[*state][obs];
    *state = b1_10_q25_NEXT[*state][obs];
    return c;
}
