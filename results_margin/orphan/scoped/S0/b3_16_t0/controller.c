/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 13 observations. */
#include <stdint.h>
#define B3_16_T0_N_STATES 2
#define B3_16_T0_N_OBS 13
#define B3_16_T0_INITIAL 0
static const uint8_t b3_16_t0_CMD[2][13] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 3},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2, 3}
};
static const uint8_t b3_16_t0_NEXT[2][13] = {
    {1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_16_t0_initial(void) { return 0u; }
unsigned b3_16_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b3_16_t0_CMD[*state][obs];
    *state = b3_16_t0_NEXT[*state][obs];
    return c;
}
