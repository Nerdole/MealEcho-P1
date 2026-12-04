/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 7 observations. */
#include <stdint.h>
#define B4_12_T0_N_STATES 3
#define B4_12_T0_N_OBS 7
#define B4_12_T0_INITIAL 0
static const uint8_t b4_12_t0_CMD[3][7] = {
    {2, 0, 0, 0, 0, 2, 0},
    {2, 0, 0, 0, 0, 1, 0},
    {0, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b4_12_t0_NEXT[3][7] = {
    {1, 2, 0, 0, 1, 0, 1},
    {2, 1, 1, 1, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_12_t0_initial(void) { return 0u; }
unsigned b4_12_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 7u) return 0u;
    c = b4_12_t0_CMD[*state][obs];
    *state = b4_12_t0_NEXT[*state][obs];
    return c;
}
