/* Independent L-value summation by largest prime factor.
   Input: a_p in increasing prime order, generated separately.
   Smooth part enumerated recursively; nonsmooth part n=p*m with p>sqrt(B). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <float.h>
#include <inttypes.h>
#include <assert.h>
static uint64_t B,N,r, qnum;
static int *sp,*aps,*am, *pr;
static int np;
static long double q, low[32768], *high, S, A;
static void add(uint64_t n, int64_t an) {
    if (!an) return;
    long double v=(2.0L*(long double)an/(long double)n)*low[n%32768]*high[n/32768];
    S+=v; A+=fabsl(v);
}
static void smooth(uint64_t n, int64_t an, int start) {
    add(n,an);
    for (int i=start;i<np && (uint64_t)pr[i]<=B/n;i++) {
        uint64_t p=pr[i], v=n*p;
        int64_t a0=1,a1=aps[p], a=a1;
        while (v<=B) {
            smooth(v,an*a,i+1);
            if (v>B/p) break;
            int64_t a2=(N%p==0) ? a1*aps[p] : a1*aps[p]-(int64_t)p*a0;
            a0=a1; a1=a2; a=a2; v*=p;
        }
    }
}
int main(int argc,char **argv) {
    if(argc!=4 || LDBL_MANT_DIG!=64) return 2;
    B=strtoull(argv[1],0,10); N=strtoull(argv[2],0,10); qnum=strtoull(argv[3],0,10);
    r=(uint64_t)sqrtl(B); while((r+1)*(r+1)<=B)r++; while(r*r>B)r--;
    q=(long double)qnum/0x1p63L;
    if(q<0.125L || q>=1 || powl(q,(long double)B)<LDBL_MIN*0x1p64L) return 3;
    low[0]=1; for(int i=1;i<32768;i++)low[i]=low[i-1]*q;
    high=calloc(B/32768+1,sizeof(*high)); high[0]=1;
    long double block=low[32767]*q;
    for(uint64_t i=1;i<=B/32768;i++)high[i]=high[i-1]*block;
    sp=calloc(r+1,sizeof(int)); aps=calloc(r+1,sizeof(int)); am=calloc(r+1,sizeof(int)); pr=calloc(r+1,sizeof(int));
    if(!sp||!aps||!am||!pr||!high)return 4;
    for(uint64_t i=2;i<=r;i++) if(!sp[i]) {
        pr[np++]=(int)i; for(uint64_t j=i;j<=r;j+=i) if(!sp[j])sp[j]=(int)i;
    }
    for(int i=0;i<np;i++) if(scanf("%d",&aps[pr[i]])!=1)return 5;
    am[1]=1;
    for(uint64_t n=2;n<=r;n++){
        int p=sp[n], a0=1,a1=aps[p]; uint64_t m=n/p;
        while(m%p==0) {m/=p; int a2=(N%p==0)?a1*aps[p]:a1*aps[p]-p*a0; a0=a1;a1=a2;}
        am[n]=a1*am[m];
    }
    smooth(1,1,0);
    /* Segmented independent prime sieve to align the remaining coefficients. */
    const uint64_t SEG=1<<20; unsigned char *s=malloc(SEG);
    for(uint64_t lo=r+1;lo<=B;lo+=SEG){
        uint64_t hi=lo+SEG-1; if(hi>B)hi=B;
        for(uint64_t i=0;i<=hi-lo;i++)s[i]=0;
        for(int i=0;i<np;i++){
            uint64_t p=pr[i]; if(p*p>hi)break;
            uint64_t j=(lo+p-1)/p*p; if(j<p*p)j=p*p;
            for(;j<=hi;j+=p)s[j-lo]=1;
        }
        for(uint64_t p=lo;p<=hi;p++) if(!s[p-lo]){
            int ap; if(scanf("%d",&ap)!=1)return 6;
            for(uint64_t m=1;m<=B/p;m++) add(p*m,(int64_t)ap*am[m]);
        }
    }
    int extra; if(scanf("%d",&extra)==1)return 7;
    printf("S %.21Le\nABSUM %.21Le\n",S,A);
    return 0;
}
