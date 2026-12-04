/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 10 observations. */
#include <stdint.h>
#define B3_1_Q25_N_STATES 2
#define B3_1_Q25_N_OBS 10
#define B3_1_Q25_INITIAL 0
static const uint8_t b3_1_q25_CMD[2][10] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 2, 0, 0, 0}
};
static const uint8_t b3_1_q25_NEXT[2][10] = {
    {0, 0, 1, 1, 0, 0, 0, 1, 0, 0},
    {0, 1, 0, 0, 1, 1, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_1_q25_initial(void) { return 0u; }
unsigned b3_1_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b3_1_q25_CMD[*state][obs];
    *state = b3_1_q25_NEXT[*state][obs];
    return c;
}
