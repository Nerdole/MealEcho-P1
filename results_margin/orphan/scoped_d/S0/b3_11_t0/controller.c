/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 9 observations. */
#include <stdint.h>
#define B3_11_T0_N_STATES 2
#define B3_11_T0_N_OBS 9
#define B3_11_T0_INITIAL 0
static const uint8_t b3_11_t0_CMD[2][9] = {
    {0, 0, 0, 0, 0, 0, 0, 1, 0},
    {0, 0, 0, 0, 0, 0, 0, 2, 3}
};
static const uint8_t b3_11_t0_NEXT[2][9] = {
    {1, 1, 1, 0, 0, 0, 1, 0, 0},
    {0, 0, 0, 1, 1, 1, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_11_t0_initial(void) { return 0u; }
unsigned b3_11_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b3_11_t0_CMD[*state][obs];
    *state = b3_11_t0_NEXT[*state][obs];
    return c;
}
