/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 12 observations. */
#include <stdint.h>
#define B3_8_Q25_N_STATES 3
#define B3_8_Q25_N_OBS 12
#define B3_8_Q25_INITIAL 0
static const uint8_t b3_8_q25_CMD[3][12] = {
    {0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 3, 0},
    {0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 2}
};
static const uint8_t b3_8_q25_NEXT[3][12] = {
    {1, 1, 2, 2, 2, 1, 2, 0, 0, 2, 0, 2},
    {0, 2, 1, 1, 1, 2, 1, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_8_q25_initial(void) { return 0u; }
unsigned b3_8_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 12u) return 0u;
    c = b3_8_q25_CMD[*state][obs];
    *state = b3_8_q25_NEXT[*state][obs];
    return c;
}
