/* Nexus K=1 controller, GRU seed 0, 72 observations x 2 bits = 18 bytes.
   commands: 0=AVANCER, 1=GAUCHE, 2=DROITE, 3=ATTENDRE
   index = ((front*2+left)*2+right)*9 + (fwd+1)*3 + (right_sign+1) */
#include <stdint.h>
static const uint8_t NEXUS_T[18] = {101,10,20,9,64,162,0,128,0,101,90,86,89,85,166,101,149,149};
static inline uint8_t nexus_step(uint8_t f, uint8_t l, uint8_t r, int8_t fwd, int8_t rs){
  uint8_t i = (uint8_t)((((f*2+l)*2+r)*9) + (fwd+1)*3 + (rs+1));
  return (NEXUS_T[i >> 2] >> ((i & 3)*2)) & 3; }
