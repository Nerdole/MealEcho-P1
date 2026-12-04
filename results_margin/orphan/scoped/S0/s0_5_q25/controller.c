/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 1 etats x 2 observations. */
#include <stdint.h>
#define S0_5_Q25_N_STATES 1
#define S0_5_Q25_N_OBS 2
#define S0_5_Q25_INITIAL 0
static const uint8_t s0_5_q25_CMD[1][2] = {
    {0, 0}
};
static const uint8_t s0_5_q25_NEXT[1][2] = {
    {0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s0_5_q25_initial(void) { return 0u; }
unsigned s0_5_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s0_5_q25_CMD[*state][obs];
    *state = s0_5_q25_NEXT[*state][obs];
    return c;
}
