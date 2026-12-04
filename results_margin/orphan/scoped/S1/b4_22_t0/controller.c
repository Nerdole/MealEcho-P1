/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 5 etats x 13 observations. */
#include <stdint.h>
#define B4_22_T0_N_STATES 5
#define B4_22_T0_N_OBS 13
#define B4_22_T0_INITIAL 0
static const uint8_t b4_22_t0_CMD[5][13] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 2, 0},
    {2, 4, 0, 0, 0, 0, 0, 0, 0, 4, 1, 2, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0}
};
static const uint8_t b4_22_t0_NEXT[5][13] = {
    {1, 4, 2, 0, 3, 0, 3, 2, 3, 4, 1, 1, 4},
    {2, 2, 4, 3, 4, 4, 1, 1, 1, 3, 0, 4, 0},
    {3, 0, 0, 4, 4, 1, 0, 3, 2, 0, 0, 0, 0},
    {0, 3, 0, 4, 0, 2, 0, 0, 0, 4, 0, 0, 0},
    {0, 1, 1, 2, 1, 1, 2, 3, 1, 3, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_22_t0_initial(void) { return 0u; }
unsigned b4_22_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b4_22_t0_CMD[*state][obs];
    *state = b4_22_t0_NEXT[*state][obs];
    return c;
}
