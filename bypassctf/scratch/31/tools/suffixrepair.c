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
static unsigned char bestPt[N];
static uint32_t target;
static int checkL(const unsigned char *L){
    unsigned char sorted[N];
    int count[256]; memset(count,0,sizeof(count));
    for(int i=0;i<N;i++) count[L[i]]++;
    int pos=0;
    for(int v=0;v<256;v++){ for(int k=0;k<count[v];k++) sorted[pos++]=v; }
    int Fpos[256][N]; int Fcnt[256]; memset(Fcnt,0,sizeof(Fcnt));
    for(int j=0;j<N;j++){ unsigned char c=sorted[j]; Fpos[c][Fcnt[c]++]=j; }
    int cnt[256]; memset(cnt,0,sizeof(cnt));
    int lf[N];
    for(int i=0;i<N;i++){ unsigned char c=L[i]; int k=cnt[c]++; lf[i]=Fpos[c][k]; }
    unsigned char seen[N]; memset(seen,0,N);
    int ncy=0;
    for(int i=0;i<N;i++){
        if(!seen[i]){ ncy++; int j=i; while(!seen[j]){ seen[j]=1; j=lf[j]; } }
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
        if(crc32b(out,N)==target){ memcpy(bestPt,out,N); return 1; }
    }
    return 0;
}

static unsigned char alpha[256]; static int nalpha;
static unsigned char cur[N];
static long long tested=0;

static int rec(int pos, int end){
    if(pos==end){
        tested++;
        return checkL(cur);
    }
    for(int i=0;i<nalpha;i++){
        cur[pos]=alpha[i];
        if(rec(pos+1,end)) return 1;
    }
    return 0;
}

int main(int argc,char**argv){
    if(argc<4){ fprintf(stderr,"usage: %s Lhex targetcrc maxsuffix\n",argv[0]); return 2; }
    crc_init();
    const char *hex=argv[1];
    if(strlen(hex)!=2*N){ fprintf(stderr,"len %zu\n",strlen(hex)); return 2; }
    unsigned char L[N];
    for(int i=0;i<N;i++){ unsigned v; sscanf(hex+2*i,"%2x",&v); L[i]=(unsigned char)v; }
    target=(uint32_t)strtoul(argv[2],0,10);
    int maxsuf=atoi(argv[3]);
    const char *al="23456789ABCDEFGHJKLMNPQRSTUVWXYZ|0123456789";
    memset(allowed,0,sizeof(allowed));
    nalpha=0;
    for(const char*p=al;*p;p++){ allowed[(unsigned char)*p]=1; alpha[nalpha++]=(unsigned char)*p; }
    for(int suflen=1; suflen<=maxsuf; suflen++){
        int s=N-suflen;
        memcpy(cur,L,N);
        /* restrict suffix alphabet: exclude '|' and 0/1 unless needed; keep simple: full alpha minus '|' */
        /* We'll temporarily narrow alpha for suffix */
        unsigned char saveAlpha[256]; int saveN=nalpha;
        memcpy(saveAlpha,alpha,nalpha);
        /* check if prefix already has '|' */
        int hasBar=0; for(int i=0;i<s;i++) if(L[i]=='|') hasBar=1;
        nalpha=0;
        for(int i=0;i<saveN;i++){
            unsigned char c=saveAlpha[i];
            if(c=='|' && hasBar) continue;
            alpha[nalpha++]=c;
        }
        if(rec(s,N)){
            printf("FOUND suflen=%d start=%d\n",suflen,s);
            printf("PT="); for(int i=0;i<N;i++) putchar(bestPt[i]); printf("\n");
            return 0;
        }
        memcpy(alpha,saveAlpha,saveN); nalpha=saveN;
        fprintf(stderr,"suflen %d done tested=%lld\n",suflen,tested);
    }
    printf("NONE tested=%lld\n",tested);
    return 1;
}
