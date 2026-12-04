/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 1 etats x 6 observations. */
#include <stdint.h>
#define B0_23_Q25_N_STATES 1
#define B0_23_Q25_N_OBS 6
#define B0_23_Q25_INITIAL 0
static const uint8_t b0_23_q25_CMD[1][6] = {
    {0, 0, 0, 0, 1, 0}
};
static const uint8_t b0_23_q25_NEXT[1][6] = {
    {0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_23_q25_initial(void) { return 0u; }
unsigned b0_23_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 6u) return 0u;
    c = b0_23_q25_CMD[*state][obs];
    *state = b0_23_q25_NEXT[*state][obs];
    return c;
}
