/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 5 etats x 9 observations. */
#include <stdint.h>
#define B4_5_Q25_N_STATES 5
#define B4_5_Q25_N_OBS 9
#define B4_5_Q25_INITIAL 0
static const uint8_t b4_5_q25_CMD[5][9] = {
    {2, 4, 0, 0, 0, 0, 0, 0, 2},
    {2, 0, 0, 0, 0, 0, 2, 0, 0},
    {0, 4, 0, 0, 0, 0, 1, 0, 2},
    {0, 4, 0, 0, 0, 0, 3, 0, 2},
    {2, 0, 0, 0, 0, 0, 0, 0, 2}
};
static const uint8_t b4_5_q25_NEXT[5][9] = {
    {4, 3, 1, 1, 3, 2, 4, 2, 4},
    {0, 1, 4, 4, 1, 1, 0, 0, 1},
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 3, 0, 1}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_5_q25_initial(void) { return 0u; }
unsigned b4_5_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b4_5_q25_CMD[*state][obs];
    *state = b4_5_q25_NEXT[*state][obs];
    return c;
}
