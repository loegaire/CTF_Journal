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

static void permute(unsigned char *Lp, int *idx, int k, int start, int *foundp){
    /* generate permutations of values at idx[0..k-1] */
    if(*foundp) return;
    if(start==k){
        if(checkL(Lp)){ *foundp=1; }
        return;
    }
    for(int i=start;i<k;i++){
        /* swap idx[start], idx[i] values */
        unsigned char tmp=Lp[idx[start]]; Lp[idx[start]]=Lp[idx[i]]; Lp[idx[i]]=tmp;
        permute(Lp, idx, k, start+1, foundp);
        tmp=Lp[idx[start]]; Lp[idx[start]]=Lp[idx[i]]; Lp[idx[i]]=tmp;
        if(*foundp) return;
    }
}

int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage: %s Lhex targetcrc [maxk]\n",argv[0]); return 2; }
    crc_init();
    const char *hex=argv[1];
    if(strlen(hex)!=2*N){ fprintf(stderr,"len %zu\n",strlen(hex)); return 2; }
    unsigned char L[N];
    for(int i=0;i<N;i++){ unsigned v; sscanf(hex+2*i,"%2x",&v); L[i]=(unsigned char)v; }
    target=(uint32_t)strtoul(argv[2],0,10);
    int maxk = argc>3? atoi(argv[3]) : 4;
    const char *al="23456789ABCDEFGHJKLMNPQRSTUVWXYZ|0123456789";
    memset(allowed,0,sizeof(allowed));
    for(const char*p=al;*p;p++) allowed[(unsigned char)*p]=1;
    int found=0;
    if(checkL(L)){ printf("FOUND k=0\n"); found=1; }
    if(!found && maxk>=2){
        for(int i=0;i<N && !found;i++) for(int j=i+1;j<N && !found;j++){
            unsigned char Lp[N]; memcpy(Lp,L,N);
            unsigned char t=Lp[i]; Lp[i]=Lp[j]; Lp[j]=t;
            if(checkL(Lp)){ printf("FOUND k=2 swap %d %d\n",i,j); found=1; }
        }
    }
    if(!found && maxk>=3){
        for(int i=0;i<N && !found;i++) for(int j=i+1;j<N && !found;j++) for(int k=j+1;k<N && !found;k++){
            int idx[3]={i,j,k}; unsigned char Lp[N]; memcpy(Lp,L,N);
            int f=0; permute(Lp,idx,3,0,&f);
            if(f){ printf("FOUND k=3 %d %d %d\n",i,j,k); found=1; }
        }
    }
    if(!found && maxk>=4){
        for(int i=0;i<N && !found;i++) for(int j=i+1;j<N && !found;j++) for(int k=j+1;k<N && !found;k++) for(int l=k+1;l<N && !found;l++){
            int idx[4]={i,j,k,l}; unsigned char Lp[N]; memcpy(Lp,L,N);
            int f=0; permute(Lp,idx,4,0,&f);
            if(f){ printf("FOUND k=4 %d %d %d %d\n",i,j,k,l); found=1; }
        }
    }
    if(found){ printf("PT="); for(int i=0;i<N;i++) putchar(bestPt[i]); printf("\n"); return 0; }
    printf("NONE\n");
    return 1;
}
