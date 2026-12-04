/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 10 observations. */
#include <stdint.h>
#define B4_1_T0_N_STATES 7
#define B4_1_T0_N_OBS 10
#define B4_1_T0_INITIAL 0
static const uint8_t b4_1_t0_CMD[7][10] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 2, 0},
    {2, 4, 0, 0, 0, 0, 0, 1, 2, 0},
    {0, 0, 0, 0, 0, 0, 0, 2, 0, 0},
    {4, 0, 0, 0, 0, 0, 4, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 2, 0, 0, 0},
    {0, 4, 0, 0, 0, 0, 3, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 1, 0, 0, 0}
};
static const uint8_t b4_1_t0_NEXT[7][10] = {
    {1, 3, 0, 0, 0, 6, 1, 1, 1, 3},
    {2, 5, 2, 1, 2, 3, 2, 0, 2, 0},
    {4, 2, 3, 3, 4, 4, 5, 0, 2, 0},
    {0, 1, 1, 2, 1, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_1_t0_initial(void) { return 0u; }
unsigned b4_1_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b4_1_t0_CMD[*state][obs];
    *state = b4_1_t0_NEXT[*state][obs];
    return c;
}
