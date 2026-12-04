/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 2 observations. */
#include <stdint.h>
#define S2_0_Q25_N_STATES 3
#define S2_0_Q25_N_OBS 2
#define S2_0_Q25_INITIAL 0
static const uint8_t s2_0_q25_CMD[3][2] = {
    {0, 0},
    {0, 0},
    {1, 1}
};
static const uint8_t s2_0_q25_NEXT[3][2] = {
    {2, 1},
    {1, 1},
    {2, 2}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s2_0_q25_initial(void) { return 0u; }
unsigned s2_0_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s2_0_q25_CMD[*state][obs];
    *state = s2_0_q25_NEXT[*state][obs];
    return c;
}
