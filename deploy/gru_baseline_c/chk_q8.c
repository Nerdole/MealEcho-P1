#include <stdio.h>
#include <stdint.h>
#include <math.h>
uint8_t gru_step(const float x[10]); extern void gru_reset(void);
#include "vec_q8.h"
int main(void){ int bad=0, last=-1; for(int i=0;i<NV;i++){ if(VC[i][1]==0) gru_reset(); int c=gru_step(VX[i]); if(c!=VC[i][2]) bad++; } printf("q8 vectors %d mismatches %d\n",NV,bad); return 0; }
