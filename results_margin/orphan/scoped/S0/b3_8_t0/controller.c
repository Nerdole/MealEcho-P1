/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 12 observations. */
#include <stdint.h>
#define B3_8_T0_N_STATES 6
#define B3_8_T0_N_OBS 12
#define B3_8_T0_INITIAL 0
static const uint8_t b3_8_t0_CMD[6][12] = {
    {0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {4, 0, 0, 0, 0, 0, 0, 2, 0, 0, 3, 0},
    {1, 0, 0, 1, 0, 0, 0, 2, 0, 1, 0, 3},
    {4, 0, 1, 1, 0, 0, 0, 2, 3, 1, 3, 4},
    {4, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 4, 1, 4, 3, 1}
};
static const uint8_t b3_8_t0_NEXT[6][12] = {
    {1, 4, 1, 1, 1, 2, 5, 3, 4, 5, 0, 0},
    {0, 3, 2, 5, 0, 3, 3, 2, 0, 0, 0, 0},
    {0, 4, 1, 3, 4, 1, 4, 3, 0, 0, 0, 0},
    {0, 0, 0, 0, 2, 4, 5, 5, 0, 0, 0, 0},
    {0, 5, 4, 0, 2, 5, 5, 5, 0, 0, 0, 0},
    {0, 2, 5, 3, 4, 2, 0, 1, 0, 0, 4, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b3_8_t0_initial(void) { return 0u; }
unsigned b3_8_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 12u) return 0u;
    c = b3_8_t0_CMD[*state][obs];
    *state = b3_8_t0_NEXT[*state][obs];
    return c;
}
