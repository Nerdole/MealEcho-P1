/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 3 etats x 2 observations. */
#include <stdint.h>
#define S110_3_T0_N_STATES 3
#define S110_3_T0_N_OBS 2
#define S110_3_T0_INITIAL 0
static const uint8_t s110_3_t0_CMD[3][2] = {
    {0, 0},
    {1, 1},
    {0, 0}
};
static const uint8_t s110_3_t0_NEXT[3][2] = {
    {1, 2},
    {1, 1},
    {2, 2}
};
/* obs hors table : commande 0, etat inchange. */
unsigned s110_3_t0_initial(void) { return 0u; }
unsigned s110_3_t0_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 2u) return 0u;
    c = s110_3_t0_CMD[*state][obs];
    *state = s110_3_t0_NEXT[*state][obs];
    return c;
}
