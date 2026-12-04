#include <stdint.h>
static const uint8_t T[18] = {0};
uint8_t table_step(uint8_t obs){ return (T[obs>>2] >> ((obs&3)*2)) & 3; }
