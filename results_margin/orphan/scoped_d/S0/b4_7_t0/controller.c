/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 13 observations. */
#include <stdint.h>
#define B4_7_T0_N_STATES 7
#define B4_7_T0_N_OBS 13
#define B4_7_T0_INITIAL 0
static const uint8_t b4_7_t0_CMD[7][13] = {
    {2, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0},
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 4},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 3},
    {3, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0},
    {0, 0, 4, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0}
};
static const uint8_t b4_7_t0_NEXT[7][13] = {
    {1, 3, 2, 4, 3, 3, 0, 2, 5, 4, 2, 2, 0},
    {2, 5, 3, 2, 2, 2, 2, 3, 2, 6, 0, 3, 0},
    {1, 6, 1, 0, 1, 1, 5, 1, 3, 1, 0, 1, 0},
    {0, 1, 2, 3, 2, 0, 1, 3, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_7_t0_initial(void) { return 0u; }
unsigned b4_7_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b4_7_t0_CMD[*state][obs];
    *state = b4_7_t0_NEXT[*state][obs];
    return c;
}
