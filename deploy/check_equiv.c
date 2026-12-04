#include <stdio.h>
#include "nexus_k1_seed0.h"
int main(){ for(int f=0;f<2;f++)for(int l=0;l<2;l++)for(int r=0;r<2;r++)for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++) printf("%d %d %d %d %d %d\n",f,l,r,a,b,nexus_step(f,l,r,a,b)); return 0; }
