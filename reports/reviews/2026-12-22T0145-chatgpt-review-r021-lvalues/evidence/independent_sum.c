/* Independent R-021 finite sum using libPARI 2.19.1.
 * Usage: independent_sum N B Qd '[a1,a2,a3,a4,a6]'
 * The coefficient sieve is checked against GP ellan by check_sum_kernel.py
 * at small B. The caller supplies an independently verified dyadic Qd.
 */
#include <pari/pari.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <float.h>
#include <math.h>
#include <inttypes.h>

int main(int argc,char **argv) {
    if(argc!=5 || LDBL_MANT_DIG!=64) return 2;
    uint64_t N=strtoull(argv[1],0,10), Qd=strtoull(argv[3],0,10);
    uint32_t B=strtoul(argv[2],0,10);
    if(B<2 || B>1000000000U) return 3;
    uint32_t *spf=calloc((size_t)B+1,sizeof(*spf));
    int32_t *a=calloc((size_t)B+1,sizeof(*a));
    if(!spf || !a) return 4;
    pari_init(256000000,1000000);
    GEN E=ellinit(gp_read_str(argv[4]),NULL,DEFAULTPREC);
    if(!E) return 5;
    for(uint32_t p=2;p<=B;p++) {
        if(spf[p]) continue;
        spf[p]=p;
        if(p<=B/p) for(uint32_t j=p*p;j<=B;) {
            if(!spf[j]) spf[j]=p;
            if(B-j<p) break;
            j+=p;
        }
        pari_sp av=avma;
        long ap=itos(ellap(E,utoipos(p)));
        avma=av;
        if((long double)ap*ap>4.0L*p) return 6;
        a[p]=(int32_t)ap;
        int64_t prev2=1,prev=ap;
        uint32_t power=p;
        while(power<=B/p) {
            power*=p;
            int64_t cur=(N%p==0)?prev*ap:prev*ap-(int64_t)p*prev2;
            if(cur < INT32_MIN || cur > INT32_MAX) return 7;
            a[power]=(int32_t)cur;prev2=prev;prev=cur;
        }
        if(p%10000019U==0) {fprintf(stderr,"prime %u\n",p);fflush(stderr);}
    }
    a[1]=1;
    long double q=(long double)Qd/9223372036854775808.0L;
    long double power=1,s=0,ab=0,comp=0,cs=0;
    for(uint32_t n=1;n<=B;n++) {
        if(n>1) {
            uint32_t p=spf[n],m=n,pe=1;
            while(m%p==0) {m/=p;pe*=p;}
            if(m>1) {
                int64_t v=(int64_t)a[pe]*a[m];
                if(v<INT32_MIN || v>INT32_MAX) return 8;
                a[n]=(int32_t)v;
            }
        }
        power*=q;
        long double t=(2.0L*a[n]/n)*power;
        s+=t;ab+=fabsl(t);
        long double y=t-comp,z=cs+y;
        comp=(z-cs)-y;cs=z;
    }
    printf("S %.21Le\nABSUM %.21Le\nCOMPENSATED %.21Le\n",s,ab,cs);
    pari_close();free(a);free(spf);return 0;
}
