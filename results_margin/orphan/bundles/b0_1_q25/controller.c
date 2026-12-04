/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 1 etats x 10 observations. */
#include <stdint.h>
#define B0_1_Q25_N_STATES 1
#define B0_1_Q25_N_OBS 10
#define B0_1_Q25_INITIAL 0
static const uint8_t b0_1_q25_CMD[1][10] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b0_1_q25_NEXT[1][10] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_1_q25_initial(void) { return 0u; }
unsigned b0_1_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b0_1_q25_CMD[*state][obs];
    *state = b0_1_q25_NEXT[*state][obs];
    return c;
}
