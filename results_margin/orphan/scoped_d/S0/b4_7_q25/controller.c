/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 7 etats x 13 observations. */
#include <stdint.h>
#define B4_7_Q25_N_STATES 7
#define B4_7_Q25_N_OBS 13
#define B4_7_Q25_INITIAL 0
static const uint8_t b4_7_q25_CMD[7][13] = {
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 3, 0, 2, 0},
    {2, 0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 0, 4},
    {0, 0, 0, 3, 0, 1, 0, 0, 0, 0, 2, 3, 1},
    {2, 4, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 2},
    {3, 0, 0, 1, 0, 1, 0, 0, 0, 1, 3, 1, 0},
    {3, 3, 4, 0, 0, 4, 0, 0, 0, 4, 1, 4, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
};
static const uint8_t b4_7_q25_NEXT[7][13] = {
    {1, 0, 6, 2, 1, 3, 1, 6, 1, 2, 0, 1, 2},
    {2, 0, 0, 0, 1, 0, 4, 2, 1, 1, 0, 3, 0},
    {0, 4, 5, 0, 0, 0, 6, 2, 3, 0, 0, 0, 0},
    {0, 0, 3, 5, 3, 1, 6, 6, 5, 4, 0, 4, 0},
    {0, 3, 0, 0, 3, 0, 6, 0, 4, 5, 0, 0, 0},
    {0, 0, 0, 3, 6, 0, 0, 2, 1, 5, 0, 0, 0},
    {0, 0, 2, 0, 4, 5, 5, 3, 6, 2, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_7_q25_initial(void) { return 0u; }
unsigned b4_7_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 13u) return 0u;
    c = b4_7_q25_CMD[*state][obs];
    *state = b4_7_q25_NEXT[*state][obs];
    return c;
}
