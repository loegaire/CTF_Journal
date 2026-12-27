
#include <stdio.h>
#include <string.h>
#define NJ 5
#define NO 3
#define NM 3
static int job[NJ][NO][2]={{{1,2},{2,4},{0,3}},{{0,6},{1,3},{2,8}},{{2,3},{0,5},{1,7}},{{1,2},{2,2},{0,8}},{{0,4},{1,3},{2,5}}};
static int prog[NJ], jr[NJ], mr[NM];
static int seq[15]; static int bestseq[15];
static int best=1000000;
static int remJobWork[NJ][NO+1]; // suffix duration sums per job
static int remMachWork[NM];
static int machDur[NJ][NO];
static void dfs(int step){
    if(step==15){
        int mk=0;
        for(int j=0;j<NJ;j++) if(jr[j]>mk) mk=jr[j];
        for(int m=0;m<NM;m++) if(mr[m]>mk) mk=mr[m];
        if(mk<best){best=mk; memcpy(bestseq,seq,sizeof(seq));}
        else if(mk==best){ if(memcmp(seq,bestseq,sizeof(seq))<0) memcpy(bestseq,seq,sizeof(seq)); }
        return;
    }
    // lower bound
    int lb=0;
    for(int j=0;j<NJ;j++){
        int t=jr[j]+remJobWork[j][prog[j]];
        if(t>lb) lb=t;
    }
    for(int m=0;m<NM;m++){
        int t=mr[m]+remMachWork[m];
        if(t>lb) lb=t;
    }
    if(lb>best) return;
    for(int j=0;j<NJ;j++){
        if(prog[j]>=NO) continue;
        int m=job[j][prog[j]][0], du=job[j][prog[j]][1];
        int st = jr[j]>mr[m]?jr[j]:mr[m];
        int en=st+du;
        int oldjr=jr[j], oldmr=mr[m];
        jr[j]=en; mr[m]=en; prog[j]++; seq[step]=j;
        remJobWork[j][prog[j]]-=0; // handled via rem arrays below
        remMachWork[m]-=du;
        // need remJobWork for this job updated: suffix sums precomputed; access via [prog] works
        dfs(step+1);
        remMachWork[m]+=du;
        prog[j]--; jr[j]=oldjr; mr[m]=oldmr;
    }
}
int main(){
    for(int j=0;j<NJ;j++){
        remJobWork[j][NO]=0;
        for(int k=NO-1;k>=0;k--) remJobWork[j][k]=remJobWork[j][k+1]+job[j][k][1];
    }
    memset(remMachWork,0,sizeof(remMachWork));
    for(int j=0;j<NJ;j++) for(int k=0;k<NO;k++) remMachWork[job[j][k][0]]+=job[j][k][1];
    dfs(0);
    printf("best %d\nseq:",best);
    for(int i=0;i<15;i++) printf("%d%c",bestseq[i],i==14?'\n':',');
    return 0;
}
