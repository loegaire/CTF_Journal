#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint32_t crc32_tab[256];
static void crc_init(void){
    for(uint32_t i=0;i<256;i++){
        uint32_t c=i;
        for(int k=0;k<8;k++) c = (c&1)? 0xEDB88320u^(c>>1) : (c>>1);
        crc32_tab[i]=c;
    }
}
static uint32_t crc32b(const unsigned char*b,int n){
    uint32_t c=0xFFFFFFFFu;
    for(int i=0;i<n;i++) c=crc32_tab[(c^b[i])&0xff]^(c>>8);
    return c^0xFFFFFFFFu;
}

#define N 69
static unsigned char allowed[256];
static unsigned char finalL[N];
static unsigned char bestPt[N];
static int bestpos[4], bestk; static unsigned char bestch[4];
static uint32_t target;
static int found;

static int checkL(const unsigned char *L){
    /* build Fpos: positions of each char in sorted F */
    int Fpos[256][N]; int Fcnt[256];
    memset(Fcnt,0,sizeof(Fcnt));
    unsigned char sorted[N];
    memcpy(sorted,L,N);
    /* counting sort by byte value */
    int count[256]; memset(count,0,sizeof(count));
    for(int i=0;i<N;i++) count[L[i]]++;
    int pos=0;
    for(int v=0;v<256;v++){ for(int k=0;k<count[v];k++) sorted[pos++]=v; }
    for(int j=0;j<N;j++){ unsigned char c=sorted[j]; Fpos[c][Fcnt[c]++]=j; }
    int cnt[256]; memset(cnt,0,sizeof(cnt));
    int lf[N];
    for(int i=0;i<N;i++){ unsigned char c=L[i]; int k=cnt[c]++; lf[i]=Fpos[c][k]; }
    /* single cycle check */
    unsigned char seen[N]; memset(seen,0,N);
    int ncy=0;
    for(int i=0;i<N;i++){
        if(!seen[i]){
            ncy++; int j=i;
            while(!seen[j]){ seen[j]=1; j=lf[j]; }
        }
    }
    if(ncy!=1) return 0;
    unsigned char out[N];
    for(int p=0;p<N;p++){
        int row=p;
        for(int i=N-1;i>=0;i--){ out[i]=L[row]; row=lf[row]; }
        if(out[2]!='|') continue;
        if(out[0]<'0'||out[0]>'9') continue;
        if(out[1]<'0'||out[1]>'9') continue;
        int ok=1;
        for(int i=0;i<N;i++) if(!allowed[out[i]]){ ok=0; break; }
        if(!ok) continue;
        if(crc32b(out,N)==target){
            memcpy(bestPt,out,N);
            return 1;
        }
    }
    return 0;
}

int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage: %s Lhex targetcrc [maxk]\n",argv[0]); return 2; }
    crc_init();
    const char *hex=argv[1];
    if(strlen(hex)!=2*N){ fprintf(stderr,"len %zu\n",strlen(hex)); return 2; }
    unsigned char L[N];
    for(int i=0;i<N;i++){ unsigned v; sscanf(hex+2*i,"%2x",&v); L[i]=(unsigned char)v; }
    target=(uint32_t)strtoul(argv[2],0,10);
    int maxk = argc>3? atoi(argv[3]) : 2;
    const char *al="23456789ABCDEFGHJKLMNPQRSTUVWXYZ|0123456789";
    memset(allowed,0,sizeof(allowed));
    for(const char*p=al;*p;p++) allowed[(unsigned char)*p]=1;

    /* candidate chars per position: allowed chars plus original */
    unsigned char cand[N][64]; int ncand[N];
    for(int i=0;i<N;i++){
        int m=0;
        for(const char*p=al;*p;p++) cand[i][m++]=(unsigned char)*p;
        if(!allowed[L[i]]) { /* original not allowed: can't keep, but include anyway for completeness */ }
        ncand[i]=m;
    }
    /* k=0 */
    if(checkL(L)){ printf("FOUND k=0\n"); printf("PT="); for(int i=0;i<N;i++) putchar(bestPt[i]); printf("\n"); return 0; }
    if(maxk>=1){
        for(int i=0;i<N;i++){
            unsigned char Lp[N]; memcpy(Lp,L,N);
            for(int a=0;a<ncand[i];a++){
                Lp[i]=cand[i][a]; if(Lp[i]==L[i]) continue;
                if(checkL(Lp)){ printf("FOUND k=1 pos=%d char=%c\n",i,Lp[i]); printf("PT="); for(int i2=0;i2<N;i2++) putchar(bestPt[i2]); printf("\n"); return 0; }
            }
        }
        fprintf(stderr,"k=1 done\n");
    }
    long long tested=0;
    if(maxk>=2){
        for(int i=0;i<N;i++) for(int j=i+1;j<N;j++){
            unsigned char Lp[N]; memcpy(Lp,L,N);
            for(int a=0;a<ncand[i];a++){
                unsigned char ci=cand[i][a]; if(ci==L[i]) { continue; } /* require change */
                for(int b=0;b<ncand[j];b++){
                    unsigned char cj=cand[j][b]; if(cj==L[j]) continue;
                    Lp[i]=ci; Lp[j]=cj;
                    tested++;
                    if(checkL(Lp)){ printf("FOUND k=2 pos=%d,%d char=%c,%c\n",i,j,ci,cj); printf("PT="); for(int i2=0;i2<N;i2++) putchar(bestPt[i2]); printf("\n"); return 0; }
                }
            }
        }
        fprintf(stderr,"k=2 done tested=%lld\n",tested);
    }
    printf("NONE\n");
    return 1;
}
