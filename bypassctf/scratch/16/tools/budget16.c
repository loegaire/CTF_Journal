
#include <stdio.h>
#include <string.h>
#define N 24
static int cost[N][3]={{6,17,11},{19,14,5},{12,15,7},{16,14,3},{6,5,17},{14,18,18},{5,10,16},{9,3,16},{9,17,3},{4,17,14},{14,16,14},{18,11,4},{18,14,15},{15,13,9},{6,14,13},{8,11,11},{3,6,18},{5,7,13},{19,7,15},{12,19,8},{8,3,10},{18,14,6},{5,3,17},{17,14,5}};
static int val[N]={72,112,128,190,120,96,19,180,161,82,180,29,162,38,158,195,20,12,160,39,110,91,186,149};
static int bud[3]={94,89,105};
static int suf[N+1];
static long long best=-1; static unsigned int bestmask=0;
static int cmp_lex(unsigned int A, unsigned int B){
    int ia=0, ib=0;
    while(1){
        while(ia<N && !((A>>ia)&1)) ia++;
        while(ib<N && !((B>>ib)&1)) ib++;
        if(ia>=N && ib>=N) return 0;
        if(ia>=N) return -1;
        if(ib>=N) return 1;
        if(ia!=ib) return ia<ib ? -1 : 1;
        ia++; ib++;
    }
}
static void dfs(int i,int c1,int c2,int c3,long long v,unsigned int mask){
    if(v + suf[i] < best) return;
    if(i==N){
        if(v>best || (v==best && cmp_lex(mask,bestmask)<0)){ best=v; bestmask=mask; }
        return;
    }
    if(v + suf[i+1] >= best) dfs(i+1,c1,c2,c3,v,mask);
    if(c1+cost[i][0]<=bud[0] && c2+cost[i][1]<=bud[1] && c3+cost[i][2]<=bud[2]){
        dfs(i+1,c1+cost[i][0],c2+cost[i][1],c3+cost[i][2],v+val[i],mask|(1u<<i));
    }
}
int main(){
    suf[N]=0;
    for(int i=N-1;i>=0;i--) suf[i]=suf[i+1]+val[i];
    dfs(0,0,0,0,0,0);
    printf("best %lld\nmask %u\nitems:",best,bestmask);
    for(int i=0;i<N;i++) if((bestmask>>i)&1) printf("%d,",i);
    printf("\n");
    return 0;
}
