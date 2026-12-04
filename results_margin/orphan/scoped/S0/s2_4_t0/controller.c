/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 2 observations. */
#include <stdint.h>
#define S2_4_T0_N_STATES 2
#define S2_4_T0_N_OBS 2
#define S2_4_T0_INITIAL 0
static const uint8_t s2_4_t0_CMD[2][2] = {
    {0, 1},
    {1, 0}
};
static const uint8_t s2_4_t0_NEXT[2][2] = {
    {0, 1},
    {1, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s2_4_t0_initial(void) { return 0u; }
unsigned s2_4_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s2_4_t0_CMD[*state][obs];
    *state = s2_4_t0_NEXT[*state][obs];
    return c;
}
