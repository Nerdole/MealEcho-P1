/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 5 etats x 10 observations. */
#include <stdint.h>
#define B4_1_Q25_N_STATES 5
#define B4_1_Q25_N_OBS 10
#define B4_1_Q25_INITIAL 0
static const uint8_t b4_1_q25_CMD[5][10] = {
    {2, 0, 0, 0, 0, 0, 4, 0, 2, 0},
    {2, 0, 0, 0, 0, 0, 0, 3, 2, 4},
    {0, 0, 0, 0, 0, 0, 1, 0, 0, 0},
    {0, 4, 0, 0, 0, 0, 2, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 4, 0, 0, 0}
};
static const uint8_t b4_1_q25_NEXT[5][10] = {
    {1, 0, 1, 2, 1, 3, 0, 3, 1, 0},
    {2, 1, 2, 4, 3, 1, 1, 0, 4, 0},
    {1, 2, 4, 1, 2, 3, 0, 0, 0, 0},
    {0, 4, 0, 0, 1, 2, 0, 0, 0, 0},
    {0, 4, 0, 3, 4, 4, 0, 0, 2, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_1_q25_initial(void) { return 0u; }
unsigned b4_1_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 10u) return 0u;
    c = b4_1_q25_CMD[*state][obs];
    *state = b4_1_q25_NEXT[*state][obs];
    return c;
}
