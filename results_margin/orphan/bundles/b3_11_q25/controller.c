/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 1 etats x 9 observations. */
#include <stdint.h>
#define B3_11_Q25_N_STATES 1
#define B3_11_Q25_N_OBS 9
#define B3_11_Q25_INITIAL 0
static const uint8_t b3_11_q25_CMD[1][9] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b3_11_q25_NEXT[1][9] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_11_q25_initial(void) { return 0u; }
unsigned b3_11_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b3_11_q25_CMD[*state][obs];
    *state = b3_11_q25_NEXT[*state][obs];
    return c;
}
