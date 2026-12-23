/* Independent segmented multiplicative reconstruction from a_p. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <float.h>
#include <fenv.h>
#include <inttypes.h>
#include <string.h>
#define SEG 1048576u
static uint64_t *bits;
static uint32_t *prefix;
static int32_t *aps;
static int composite(uint64_t p) { uint64_t i=p>>1; return (bits[i>>6]>>(i&63))&1; }
static uint32_t idx(uint64_t p) {
 uint64_t i=p>>1, w=i>>6, k=i&63;
 uint64_t mask=k ? ((UINT64_C(1)<<k)-1) : 0;
 return 1+prefix[w]+(uint32_t)__builtin_popcountll((~bits[w])&mask);
}
static int32_t ap(uint64_t p) { return p==2?aps[0]:aps[idx(p)]; }
int main(int argc,char **argv) {
 if(argc!=4 || LDBL_MANT_DIG!=64 || fegetround()!=FE_TONEAREST) return 2;
 uint64_t B=strtoull(argv[1],0,10), N=strtoull(argv[2],0,10), qd=strtoull(argv[3],0,10);
 if(B<3 || B>4000000000ull) return 3;
 uint64_t odds=(B>>1)+1, words=(odds+63)/64;
 bits=calloc(words,8); prefix=calloc(words,4); if(!bits||!prefix)return 4;
 bits[0]|=1; /* 1 is composite */
 for(uint64_t p=3;p*p<=B;p+=2) if(!composite(p))
  for(uint64_t n=p*p;n<=B;n+=2*p) {uint64_t i=n>>1;bits[i>>6]|=UINT64_C(1)<<(i&63);}
 uint32_t count=0;
 for(uint64_t w=0;w<words;w++) {prefix[w]=count;count+=__builtin_popcountll(~bits[w]);}
 aps=malloc(((size_t)count+1)*4); if(!aps)return 5;
 long a; if(scanf("%ld",&a)!=1)return 6; aps[0]=a;
 for(uint64_t p=3;p<=B;p+=2) if(!composite(p)) {
  if(scanf("%ld",&a)!=1 || (long double)a*a>4*(long double)p)return 7;
  aps[idx(p)]=a;
 }
 if(scanf("%ld",&a)==1)return 8;
 uint64_t R=sqrtl(B); while((R+1)*(R+1)<=B)R++;while(R*R>B)R--;
 uint32_t *small=malloc((R+1)*4),*rem=malloc(SEG*4);
 int64_t *val=malloc(SEG*8); if(!small||!rem||!val)return 9;
 size_t ns=0;small[ns++]=2;
 for(uint64_t p=3;p<=R;p+=2)if(!composite(p))small[ns++]=p;
 long double q=(long double)qd/0x1p63L, power=1, S=0,A=0;
 if(q<.125L||q>=1)return 10;
 for(uint64_t L=1;L<=B;L+=SEG) {
  uint64_t H=L+SEG-1<B?L+SEG-1:B, len=H-L+1;
  for(uint64_t i=0;i<len;i++){rem[i]=L+i;val[i]=1;}
  for(size_t j=0;j<ns;j++) {
   uint64_t p=small[j], start=(L+p-1)/p*p; int64_t a=ap(p);
   for(uint64_t n=start;n<=H;n+=p) {
    uint64_t i=n-L, r=rem[i]; int e=0;int64_t prev=1,cur=a;
    while(r%p==0) {r/=p;e++;if(e>1){int64_t next=a*cur-(N%p? (int64_t)p*prev:0);prev=cur;cur=next;}}
    rem[i]=r;val[i]*=cur;
   }
  }
  for(uint64_t i=0;i<len;i++) {
   if(rem[i]>1) { if(rem[i]<=R)return 11;val[i]*=ap(rem[i]); }
   power*=q;
   long double term=(2.0L*(long double)val[i]/(long double)(L+i))*power;
   S+=term;A+=fabsl(term);
  }
 }
 if(power<LDBL_MIN*0x1p64L)return 12;
 printf("S %.21Le\nA %.21Le\n",S,A);
 free(bits);free(prefix);free(aps);free(small);free(rem);free(val);return 0;
}
