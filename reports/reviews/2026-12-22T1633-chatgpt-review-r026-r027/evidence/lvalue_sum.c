/* Independent L-series accumulation using PARI's ellanQ_zv coefficient vector. */
#include <pari/pari.h>
#include <stdio.h>
#include <stdlib.h>
#include <float.h>
#include <fenv.h>
#include <stdint.h>
#include <math.h>
int main(int argc,char **argv) {
 if(argc!=4 || LDBL_MANT_DIG!=64 || fegetround()!=FE_TONEAREST)return 2;
 long B=strtol(argv[1],0,10);uint64_t qd=strtoull(argv[2],0,10);
 if(B<2||B>1000000000L)return 3;
 long double q=(long double)qd/0x1p63L;
 if(q<0.125L||q>=1)return 4;
 pari_init(3000000000UL,1000000);
 GEN E=ellinit(gp_read_str(argv[3]),NULL,DEFAULTPREC);
 if(!E)return 5;
 GEN a=ellanQ_zv(E,B);
 long double S=0,A=0,p=1;
 for(long n=1;n<=B;n++){
  p*=q;long an=(long)a[n];if(!an)continue;
  long double v=(2.0L*an/(long double)n)*p;
  S+=v;A+=fabsl(v);
 }
 if(p<LDBL_MIN*0x1p64L)return 6;
 printf("S %.21Le\nA %.21Le\n",S,A);
 pari_close();return 0;
}
