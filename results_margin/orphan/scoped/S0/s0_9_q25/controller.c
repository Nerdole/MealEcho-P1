/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S0_9_Q25_N_STATES 8
#define S0_9_Q25_N_OBS 2
#define S0_9_Q25_INITIAL 0
static const uint8_t s0_9_q25_CMD[8][2] = {
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {1, 1},
    {1, 1},
    {0, 0},
    {0, 0}
};
static const uint8_t s0_9_q25_NEXT[8][2] = {
    {7, 0},
    {1, 4},
    {5, 3},
    {7, 0},
    {5, 3},
    {6, 2},
    {1, 4},
    {6, 2}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s0_9_q25_initial(void) { return 0u; }
unsigned s0_9_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s0_9_q25_CMD[*state][obs];
    *state = s0_9_q25_NEXT[*state][obs];
    return c;
}
