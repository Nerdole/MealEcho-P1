/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 14 observations. */
#include <stdint.h>
#define B3_22_Q25_N_STATES 3
#define B3_22_Q25_N_OBS 14
#define B3_22_Q25_INITIAL 0
static const uint8_t b3_22_q25_CMD[3][14] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 3, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0}
};
static const uint8_t b3_22_q25_NEXT[3][14] = {
    {1, 2, 2, 0, 0, 0, 0, 1, 1, 0, 2, 2, 0, 0},
    {0, 1, 1, 2, 1, 1, 1, 2, 2, 0, 0, 0, 0, 0},
    {0, 0, 0, 1, 2, 2, 2, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_22_q25_initial(void) { return 0u; }
unsigned b3_22_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 14u) return 0u;
    c = b3_22_q25_CMD[*state][obs];
    *state = b3_22_q25_NEXT[*state][obs];
    return c;
}
