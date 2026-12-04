/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S2_9_Q25_N_STATES 8
#define S2_9_Q25_N_OBS 2
#define S2_9_Q25_INITIAL 0
static const uint8_t s2_9_q25_CMD[8][2] = {
    {0, 0},
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {1, 1}
};
static const uint8_t s2_9_q25_NEXT[8][2] = {
    {5, 0},
    {7, 6},
    {5, 0},
    {4, 2},
    {1, 3},
    {1, 3},
    {4, 2},
    {7, 6}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s2_9_q25_initial(void) { return 0u; }
unsigned s2_9_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s2_9_q25_CMD[*state][obs];
    *state = s2_9_q25_NEXT[*state][obs];
    return c;
}
