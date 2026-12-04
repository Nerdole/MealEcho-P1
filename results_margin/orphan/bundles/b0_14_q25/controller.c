/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 8 observations. */
#include <stdint.h>
#define B0_14_Q25_N_STATES 2
#define B0_14_Q25_N_OBS 8
#define B0_14_Q25_INITIAL 0
static const uint8_t b0_14_q25_CMD[2][8] = {
    {4, 0, 0, 0, 0, 0, 1, 0},
    {0, 0, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b0_14_q25_NEXT[2][8] = {
    {1, 0, 0, 0, 0, 1, 0, 0},
    {0, 1, 1, 1, 1, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_14_q25_initial(void) { return 0u; }
unsigned b0_14_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 8u) return 0u;
    c = b0_14_q25_CMD[*state][obs];
    *state = b0_14_q25_NEXT[*state][obs];
    return c;
}
