/* Independent recurrence sum. Input: N B floor(q*2^63), then a_p in prime order.
   The driver bounds q and checks the floating-point prerequisites. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <float.h>
#include <fenv.h>
#include <math.h>
int main(void) {
 uint64_t N,Q; long B;
 if (LDBL_MANT_DIG != 64 || fegetround()!=FE_TONEAREST) return 3;
 if (scanf("%" SCNu64 " %ld %" SCNu64,&N,&B,&Q)!=3 || B<2 || B>1000000000L) return 2;
 int32_t *s=calloc((size_t)B+1,sizeof(*s));
 int64_t *a=calloc((size_t)B+1,sizeof(*a));
 if (!s || !a) return 2;
 for (long p=2;p<=B/p;p++) if (!s[p])
   for (long j=p*p;j<=B;j+=p) if (!s[j]) s[j]=(int32_t)p;
 a[1]=1;
 for (long j=2;j<=B;j++) {
   if (!s[j]) { if (scanf("%" SCNd64,&a[j])!=1) return 2; }
   else {
     long p=s[j], t=j/p;
     a[j]=a[p]*a[t];
     if (t%p==0 && N%(uint64_t)p!=0) a[j]-=(int64_t)p*a[t/p];
   }
 }
 long double q=ldexpl((long double)Q,-63), power=1, sum=0, mag=0;
 if(q<0.5L || q>=1.0L) return 3;
 for (long j=1;j<=B;j++) {
   power=power*q;
   long double term=(2.0L*(long double)a[j]/(long double)j)*power;
   sum=sum+term; mag=mag+fabsl(term);
 }
 printf("%.25Le %.25Le\n",sum,mag);
 free(s);free(a);return 0;
}
