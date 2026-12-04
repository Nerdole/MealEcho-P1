#include <stdio.h>
#include "fsm_manual.h"
#include "vectors.h"
int main(void){ int bad=0; for(int i=0;i<NV;i++){ uint16_t s=V[i][0]; uint8_t c=fsm_step(&s,V[i][1],V[i][2],V[i][3],V[i][4],V[i][5]); if(c!=V[i][6]||s!=V[i][7]) bad++; } printf("vectors %d mismatches %d\n",NV,bad); return bad!=0; }
