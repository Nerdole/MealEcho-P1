/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 8 observations. */
#include <stdint.h>
#define B1_14_Q25_N_STATES 3
#define B1_14_Q25_N_OBS 8
#define B1_14_Q25_INITIAL 0
static const uint8_t b1_14_q25_CMD[3][8] = {
    {0, 0, 0, 0, 0, 0, 0, 0},
    {3, 0, 0, 0, 0, 0, 2, 0},
    {0, 0, 0, 0, 0, 0, 4, 4}
};
static const uint8_t b1_14_q25_NEXT[3][8] = {
    {1, 1, 1, 0, 0, 1, 0, 0},
    {2, 0, 2, 1, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b1_14_q25_initial(void) { return 0u; }
unsigned b1_14_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 8u) return 0u;
    c = b1_14_q25_CMD[*state][obs];
    *state = b1_14_q25_NEXT[*state][obs];
    return c;
}
