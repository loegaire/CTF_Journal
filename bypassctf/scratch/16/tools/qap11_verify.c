
#include <stdio.h>
#include <string.h>
static int best=2000000000; static int bestassign[11]; static int bestcount=0;
static int P[11][11]={{93,743,300,-1,-1,-1,578,-1,86,225,329},{355,231,457,-1,139,-1,693,542,-1,-1,191},{-1,547,-1,437,569,480,248,760,-1,-1,759},{347,724,-1,-1,-1,-1,627,-1,93,-1,553},{274,779,629,-1,485,162,517,222,725,115,237},{-1,615,485,434,431,175,-1,-1,551,190,574},{-1,402,518,459,188,-1,-1,-1,228,83,316},{167,628,503,434,201,704,708,486,328,404,-1},{217,154,338,86,-1,634,696,282,757,363,599},{393,-1,166,230,411,367,-1,-1,485,412,649},{611,488,529,712,-1,-1,345,765,748,382,637}};
static int D[11][11]={{0,44,35,46,11,37,56,53,23,53,32},{44,0,9,8,55,21,22,9,27,9,30},{35,9,0,11,46,18,21,18,24,18,33},{46,8,11,0,57,13,14,15,29,15,38},{11,55,46,57,0,48,67,64,28,64,43},{37,21,18,13,48,0,19,28,42,28,51},{56,22,21,14,67,19,0,29,43,29,52},{53,9,18,15,64,28,29,0,36,0,23},{23,27,24,29,28,42,43,36,0,36,15},{53,9,18,15,64,28,29,0,36,0,23},{32,30,33,38,43,51,52,23,15,23,0}};
static int I[11][11]={{0,3,4,6,1,6,0,5,0,6,4},{3,0,6,0,4,3,4,5,0,5,3},{4,6,0,2,6,0,2,3,2,0,4},{6,0,2,0,3,1,1,4,5,0,2},{1,4,6,3,0,4,2,2,2,1,4},{6,3,0,1,4,0,6,2,5,2,0},{0,4,2,1,2,6,0,0,4,1,4},{5,5,3,4,2,2,0,0,1,3,1},{0,0,2,5,2,5,4,1,0,0,2},{6,5,0,0,1,2,1,3,0,0,6},{4,3,4,2,4,0,4,1,2,6,0}};

static int order[11]={0,1,2,3,4,5,6,7,8,9,10};
static int asg[11]; static int used[11];
static void dfs(int depth,int cost){
    if(cost>=best) return;
    int i=order[depth];
    // lower bound: min placement over unused allowed for remaining
    if(depth==11){
        if(cost<best){best=cost; memcpy(bestassign,asg,sizeof(asg)); bestcount=1;}
        else if(cost==best){bestcount++;}
        return;
    }
    for(int s=0;s<11;s++){
        if(used[s]||P[i][s]<0) continue;
        int add=P[i][s];
        for(int d=0;d<depth;d++){ int j=order[d]; add+=I[i][j]*D[s][asg[j]]; }
        used[s]=1; asg[i]=s;
        dfs(depth+1,cost+add);
        used[s]=0;
    }
}
static void dfs_bound(int depth,int cost){
    if(cost>=best) return;
    if(depth==11){
        if(cost<best){best=cost; memcpy(bestassign,asg,sizeof(asg)); bestcount=1;}
        else if(cost==best){bestcount++;}
        return;
    }
    // lower bound sum of min placement over unused for remaining (ignoring conflicts)
    int lb=0;
    for(int d=depth; d<11; d++){
        int i=order[d]; int mn=2000000000;
        for(int s=0;s<11;s++) if(!used[s]&&P[i][s]>=0&&P[i][s]<mn) mn=P[i][s];
        if(mn==2000000000) return; // impossible
        lb+=mn;
    }
    if(cost+lb>=best) return;
    int i=order[depth];
    for(int s=0;s<11;s++){
        if(used[s]||P[i][s]<0) continue;
        int add=P[i][s];
        for(int d=0;d<depth;d++){ int j=order[d]; add+=I[i][j]*D[s][asg[j]]; }
        used[s]=1; asg[i]=s;
        dfs_bound(depth+1,cost+add);
        used[s]=0;
    }
}

static long long best2=1LL<<60; static int cnt2=0; static int ba2[11];
static void rec(int i,int cost){
    if(cost>=best2) return;
    if(i==11){ best2=cost; cnt2=1; memcpy(ba2,asg,sizeof(asg)); return; }
    // prune only with exact partial: remaining placement min (no pair bound)
    for(int s=0;s<11;s++){
        if(used[s]||P[i][s]<0) continue;
        int add=P[i][s];
        for(int j=0;j<i;j++) add+=I[i][j]*D[s][asg[j]];
        used[s]=1; asg[i]=s;
        rec(i+1,cost+add);
        used[s]=0;
    }
}
int main(){
    memset(used,0,sizeof(used));
    rec(0,0);
    printf("plain best %lld count %d assign:",best2,cnt2);
    for(int i=0;i<11;i++) printf("%d%c",ba2[i],i==10?'\n':',');
    // direct cost of earlier assignment 0,10,6,8,7,5,9,4,3,2,1
    int a[11]={0,10,6,8,7,5,9,4,3,2,1}; long long tot=0;
    for(int i=0;i<11;i++) tot+=P[i][a[i]];
    for(int i=0;i<11;i++) for(int j=i+1;j<11;j++) tot+=I[i][j]*D[a[i]][a[j]];
    printf("direct cost of candidate: %lld\n",tot);
    return 0;
}
