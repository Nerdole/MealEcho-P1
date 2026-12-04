/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 6 etats x 11 observations. */
#include <stdint.h>
#define B4_8_Q25_N_STATES 6
#define B4_8_Q25_N_OBS 11
#define B4_8_Q25_INITIAL 0
static const uint8_t b4_8_q25_CMD[6][11] = {
    {2, 0, 0, 0, 0, 0, 0, 1, 0, 2, 0},
    {2, 0, 0, 0, 0, 3, 0, 0, 2, 2, 1},
    {0, 0, 2, 0, 4, 0, 0, 0, 1, 0, 2},
    {1, 0, 0, 0, 0, 0, 0, 4, 3, 4, 0},
    {4, 4, 0, 0, 0, 0, 0, 2, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 3, 0, 0, 0}
};
static const uint8_t b4_8_q25_NEXT[6][11] = {
    {1, 5, 0, 0, 0, 4, 3, 0, 4, 1, 0},
    {2, 5, 1, 5, 0, 0, 4, 2, 0, 4, 0},
    {2, 0, 0, 4, 0, 1, 1, 5, 0, 5, 0},
    {0, 4, 0, 1, 3, 0, 0, 0, 0, 0, 0},
    {0, 0, 2, 3, 4, 2, 0, 4, 0, 3, 0},
    {0, 1, 4, 1, 2, 3, 0, 5, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_8_q25_initial(void) { return 0u; }
unsigned b4_8_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = b4_8_q25_CMD[*state][obs];
    *state = b4_8_q25_NEXT[*state][obs];
    return c;
}
