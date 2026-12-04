/* Genere par orphan.compilation.c -- ne pas editer. Automate de Mealy : 5 etats x 11 observations. */
#include <stdint.h>
#define RELAY6_504_N_STATES 5
#define RELAY6_504_N_OBS 11
#define RELAY6_504_INITIAL 0
static const uint8_t relay6_504_CMD[5][11] = {
    {0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0},
    {1, 0, 0, 0, 0, 0, 0, 0, 3, 3, 1},
    {1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0}
};
static const uint8_t relay6_504_NEXT[5][11] = {
    {1, 2, 2, 3, 4, 3, 0, 0, 2, 2, 4},
    {0, 0, 4, 4, 2, 3, 3, 2, 2, 0, 0},
    {0, 1, 1, 0, 0, 4, 0, 2, 3, 0, 0},
    {0, 4, 0, 1, 0, 3, 2, 4, 1, 0, 0},
    {0, 2, 0, 0, 1, 1, 0, 3, 0, 0, 0}
};
/* obs hors table : commande 0, etat inchange. */
unsigned relay6_504_initial(void) { return 0u; }
unsigned relay6_504_step(unsigned *state, unsigned obs) {
    unsigned c;
    if (obs >= 11u) return 0u;
    c = relay6_504_CMD[*state][obs];
    *state = relay6_504_NEXT[*state][obs];
    return c;
}
