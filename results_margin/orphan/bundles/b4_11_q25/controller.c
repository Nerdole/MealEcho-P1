/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 2 etats x 9 observations. */
#include <stdint.h>
#define B4_11_Q25_N_STATES 2
#define B4_11_Q25_N_OBS 9
#define B4_11_Q25_INITIAL 0
static const uint8_t b4_11_q25_CMD[2][9] = {
    {2, 0, 0, 0, 0, 0, 0, 2, 0},
    {0, 0, 0, 0, 0, 0, 0, 1, 0}
};
static const uint8_t b4_11_q25_NEXT[2][9] = {
    {1, 1, 0, 0, 0, 0, 1, 0, 0},
    {1, 0, 1, 1, 1, 1, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned b4_11_q25_initial(void) { return 0u; }
unsigned b4_11_q25_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 9u) return 0u;
    c = b4_11_q25_CMD[*state][obs];
    *state = b4_11_q25_NEXT[*state][obs];
    return c;
}
