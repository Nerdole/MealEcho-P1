/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 11 observations. */
#include <stdint.h>
#define B0_17_Q25_N_STATES 2
#define B0_17_Q25_N_OBS 11
#define B0_17_Q25_INITIAL 0
static const uint8_t b0_17_q25_CMD[2][11] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0}
};
static const uint8_t b0_17_q25_NEXT[2][11] = {
    {0, 0, 1, 1, 0, 1, 1, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_17_q25_initial(void) { return 0u; }
unsigned b0_17_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b0_17_q25_CMD[*state][obs];
    *state = b0_17_q25_NEXT[*state][obs];
    return c;
}
