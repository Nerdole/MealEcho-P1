/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 10 observations. */
#include <stdint.h>
#define B4_0_T0_N_STATES 7
#define B4_0_T0_N_OBS 10
#define B4_0_T0_INITIAL 0
static const uint8_t b4_0_t0_CMD[7][10] = {
    {2, 0, 0, 0, 0, 0, 4, 0, 2, 0},
    {2, 4, 0, 0, 0, 0, 1, 2, 2, 2},
    {0, 0, 1, 2, 0, 0, 0, 3, 0, 4},
    {0, 2, 0, 0, 0, 0, 0, 1, 2, 0},
    {0, 0, 0, 0, 0, 4, 3, 0, 0, 0},
    {4, 3, 0, 1, 0, 0, 0, 4, 2, 0},
    {0, 0, 0, 0, 0, 0, 2, 0, 0, 0}
};
static const uint8_t b4_0_t0_NEXT[7][10] = {
    {1, 5, 0, 0, 0, 1, 1, 1, 1, 4},
    {2, 0, 4, 4, 4, 0, 4, 0, 4, 0},
    {2, 0, 0, 0, 0, 6, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {0, 1, 6, 5, 2, 0, 0, 0, 6, 0},
    {0, 0, 1, 0, 1, 0, 2, 0, 0, 0},
    {0, 4, 0, 6, 6, 5, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_0_t0_initial(void) { return 0u; }
unsigned b4_0_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b4_0_t0_CMD[*state][obs];
    *state = b4_0_t0_NEXT[*state][obs];
    return c;
}
