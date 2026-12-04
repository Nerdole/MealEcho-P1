/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 9 observations. */
#include <stdint.h>
#define B4_5_T0_N_STATES 6
#define B4_5_T0_N_OBS 9
#define B4_5_T0_INITIAL 0
static const uint8_t b4_5_t0_CMD[6][9] = {
    {2, 0, 0, 0, 0, 0, 2, 4, 2},
    {2, 4, 4, 0, 0, 0, 1, 0, 0},
    {0, 4, 0, 0, 0, 0, 3, 0, 3},
    {2, 0, 0, 0, 0, 0, 0, 2, 2},
    {0, 0, 4, 0, 2, 0, 0, 0, 2},
    {0, 4, 0, 0, 2, 0, 0, 3, 0}
};
static const uint8_t b4_5_t0_NEXT[6][9] = {
    {1, 0, 1, 1, 4, 1, 4, 1, 3},
    {5, 2, 3, 0, 0, 0, 0, 5, 2},
    {1, 4, 2, 1, 1, 0, 0, 0, 0},
    {0, 2, 3, 5, 0, 0, 5, 0, 4},
    {0, 4, 1, 1, 2, 3, 3, 0, 5},
    {3, 1, 4, 1, 4, 3, 2, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_5_t0_initial(void) { return 0u; }
unsigned b4_5_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b4_5_t0_CMD[*state][obs];
    *state = b4_5_t0_NEXT[*state][obs];
    return c;
}
