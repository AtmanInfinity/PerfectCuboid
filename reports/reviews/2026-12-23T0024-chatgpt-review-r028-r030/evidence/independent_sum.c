/* Independent L-series summation. Split n by whether it has a prime factor > sqrt(B).
   Input: decimal ap values, one per prime in increasing order, through B.
   Arguments: B, conductor N, exact dyadic Qd=floor(q*2^63). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <inttypes.h>
#include <float.h>
#include <string.h>
#define SEG 262144
static long double total, correction, magnitude;
static void add(long double x) {
    long double y=x-correction, t=total+y;
    correction=(t-total)-y; total=t; magnitude+=fabsl(x);
}
int main(int argc,char **argv) {
    if(argc!=4 || LDBL_MANT_DIG!=64) return 2;
    uint64_t B=strtoull(argv[1],0,10), N=strtoull(argv[2],0,10), Q=strtoull(argv[3],0,10);
    long double q=(long double)Q/9223372036854775808.0L;
    uint32_t R=(uint32_t)sqrtl((long double)B);
    while((uint64_t)(R+1)*(R+1)<=B) R++;
    uint8_t *com=calloc(R+1,1), *seg=malloc(SEG);
    uint32_t *pr=malloc((R+1)*sizeof(*pr)), *spf=calloc(R+1,sizeof(*spf));
    int64_t *ap=calloc(R+1,sizeof(*ap)), *a=calloc(R+1,sizeof(*a)), *coef=malloc(SEG*sizeof(*coef));
    uint32_t *rem=malloc(SEG*sizeof(*rem));
    long double *gap=malloc(65536*sizeof(*gap));
    if(!com||!seg||!pr||!spf||!ap||!a||!coef||!rem||!gap) return 3;
    size_t np=0;
    for(uint32_t i=2;i<=R;i++) {
        if(!spf[i]) { spf[i]=i; pr[np++]=i;
            for(uint64_t j=(uint64_t)i*i;j<=R;j+=i) if(!spf[j]) spf[j]=i;
        }
    }
    gap[0]=1; for(int i=1;i<65536;i++) gap[i]=gap[i-1]*q;
    long double qp=1; uint64_t last=0; int ready=0;
    for(uint64_t L=2;L<=B;L+=SEG) {
        uint64_t H=L+SEG-1<B?L+SEG-1:B;
        memset(seg,0,H-L+1);
        for(size_t i=0;i<np && (uint64_t)pr[i]*pr[i]<=H;i++) {
            uint64_t p=pr[i], j=((L+p-1)/p)*p;
            if(j<p*p) j=p*p;
            for(;j<=H;j+=p) seg[j-L]=1;
        }
        for(uint64_t p=L;p<=H;p++) {
            if(seg[p-L]) continue;
            long v; if(scanf("%ld",&v)!=1 || (long double)v*v>4.0L*p) return 4;
            if(p<=R) { ap[p]=v; continue; }
            if(!ready) {
                a[1]=1;
                for(uint32_t k=2;k<=R;k++) {
                    uint32_t l=spf[k], m=k/l;
                    a[k]=ap[l]*a[m] - ((m%l==0 && N%l!=0)?(int64_t)l*a[m/l]:0);
                }
                ready=1;
            }
            uint64_t delta=p-last;
            while(delta>=65536) { qp*=gap[65535]; delta-=65535; }
            qp*=gap[delta]; last=p;
            long double power=qp;
            for(uint64_t k=1;k<=B/p;k++) {
                add(2.0L*(long double)v*(long double)a[k]*power/((long double)p*k));
                power*=qp;
            }
        }
    }
    if(scanf("%ld",&(long){0})==1) return 5;
    /* All remaining n are R-smooth. Sieve their prime powers independently. */
    long double qn=1;
    for(uint64_t L=1;L<=B;L+=SEG) {
        uint64_t H=L+SEG-1<B?L+SEG-1:B; size_t len=H-L+1;
        for(size_t j=0;j<len;j++) { rem[j]=(uint32_t)(L+j); coef[j]=1; }
        for(size_t i=0;i<np && pr[i]<=H;i++) {
            uint32_t p=pr[i]; uint64_t j=((L+p-1)/p)*p;
            for(;j<=H;j+=p) {
                size_t z=j-L; uint32_t r=rem[z];
                int64_t prev=1, cur=ap[p]; r/=p;
                while(r%p==0) {
                    r/=p; int64_t next=ap[p]*cur-(N%p?(int64_t)p*prev:0);
                    prev=cur;cur=next;
                }
                rem[z]=r;coef[z]*=cur;
            }
        }
        for(size_t j=0;j<len;j++) {
            qn*=q;
            if(rem[j]==1) add(2.0L*coef[j]*qn/(long double)(L+j));
        }
    }
    printf("S %.21Le\nABSUM %.21Le\n",total,magnitude);
    free(com);free(seg);free(pr);free(spf);free(ap);free(a);free(coef);free(rem);free(gap);
    return 0;
}
