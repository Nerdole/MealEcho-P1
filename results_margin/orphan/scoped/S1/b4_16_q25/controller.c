/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 12 observations. */
#include <stdint.h>
#define B4_16_Q25_N_STATES 4
#define B4_16_Q25_N_OBS 12
#define B4_16_Q25_INITIAL 0
static const uint8_t b4_16_q25_CMD[4][12] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0}
};
static const uint8_t b4_16_q25_NEXT[4][12] = {
    {1, 1, 1, 1, 1, 1, 1, 2, 3, 2, 1, 0},
    {1, 2, 3, 2, 3, 2, 2, 1, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_16_q25_initial(void) { return 0u; }
unsigned b4_16_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 12u) return 0u;
    c = b4_16_q25_CMD[*state][obs];
    *state = b4_16_q25_NEXT[*state][obs];
    return c;
}
