/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S1_10_Q25_N_STATES 8
#define S1_10_Q25_N_OBS 2
#define S1_10_Q25_INITIAL 0
static const uint8_t s1_10_q25_CMD[8][2] = {
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {1, 1},
    {0, 0},
    {0, 0},
    {1, 1}
};
static const uint8_t s1_10_q25_NEXT[8][2] = {
    {0, 5},
    {4, 7},
    {1, 3},
    {1, 3},
    {0, 5},
    {6, 2},
    {4, 7},
    {6, 2}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s1_10_q25_initial(void) { return 0u; }
unsigned s1_10_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s1_10_q25_CMD[*state][obs];
    *state = s1_10_q25_NEXT[*state][obs];
    return c;
}
