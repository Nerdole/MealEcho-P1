/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 12 observations. */
#include <stdint.h>
#define B0_16_Q25_N_STATES 2
#define B0_16_Q25_N_OBS 12
#define B0_16_Q25_INITIAL 0
static const uint8_t b0_16_q25_CMD[2][12] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 3, 3, 0, 3, 0}
};
static const uint8_t b0_16_q25_NEXT[2][12] = {
    {0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_16_q25_initial(void) { return 0u; }
unsigned b0_16_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 12u) return 0u;
    c = b0_16_q25_CMD[*state][obs];
    *state = b0_16_q25_NEXT[*state][obs];
    return c;
}
