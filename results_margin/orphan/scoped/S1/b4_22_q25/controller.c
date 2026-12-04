/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 4 etats x 13 observations. */
#include <stdint.h>
#define B4_22_Q25_N_STATES 4
#define B4_22_Q25_N_OBS 13
#define B4_22_Q25_INITIAL 0
static const uint8_t b4_22_q25_CMD[4][13] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 2, 0},
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0}
};
static const uint8_t b4_22_q25_NEXT[4][13] = {
    {1, 2, 2, 3, 1, 3, 2, 3, 3, 0, 0, 1, 3},
    {2, 3, 1, 2, 2, 1, 1, 1, 1, 1, 0, 2, 0},
    {1, 1, 3, 1, 3, 2, 3, 2, 2, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_22_q25_initial(void) { return 0u; }
unsigned b4_22_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b4_22_q25_CMD[*state][obs];
    *state = b4_22_q25_NEXT[*state][obs];
    return c;
}
