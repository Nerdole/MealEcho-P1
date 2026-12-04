/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 5 etats x 9 observations. */
#include <stdint.h>
#define B0_5_T0_N_STATES 5
#define B0_5_T0_N_OBS 9
#define B0_5_T0_INITIAL 0
static const uint8_t b0_5_t0_CMD[5][9] = {
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 4, 4},
    {0, 0, 0, 0, 0, 0, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 3, 0, 0},
    {0, 0, 0, 0, 0, 0, 2, 0, 4}
};
static const uint8_t b0_5_t0_NEXT[5][9] = {
    {1, 3, 0, 0, 1, 0, 4, 2, 4},
    {0, 2, 1, 4, 2, 3, 2, 0, 0},
    {0, 1, 2, 1, 0, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b0_5_t0_initial(void) { return 0u; }
unsigned b0_5_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b0_5_t0_CMD[*state][obs];
    *state = b0_5_t0_NEXT[*state][obs];
    return c;
}
