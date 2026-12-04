/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 8 etats x 2 observations. */
#include <stdint.h>
#define S2_9_T0_N_STATES 8
#define S2_9_T0_N_OBS 2
#define S2_9_T0_INITIAL 0
static const uint8_t s2_9_t0_CMD[8][2] = {
    {0, 0},
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {0, 0},
    {1, 1},
    {1, 1}
};
static const uint8_t s2_9_t0_NEXT[8][2] = {
    {5, 0},
    {4, 6},
    {2, 7},
    {2, 7},
    {3, 1},
    {3, 1},
    {5, 0},
    {4, 6}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s2_9_t0_initial(void) { return 0u; }
unsigned s2_9_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s2_9_t0_CMD[*state][obs];
    *state = s2_9_t0_NEXT[*state][obs];
    return c;
}
