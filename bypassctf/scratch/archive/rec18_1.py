import json
d=json.load(open('scratch/archive/folio18.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
states=o['states']; tc=o['transition_cost']; ec=o['emission_cost']; start=o['start']; terminal=o['terminal']; obs=o['observations']
n=len(states); T=len(obs)
print('states',states,n,'T',T,'start',start,'terminal',terminal)
print('obs first10',obs[:10])
# DP
INF=10**18
# step0
cost=[INF]*n; path=[None]*n
for j in range(n):
    cost[j]=tc[start][j]+ec[j][obs[0]]
    path[j]=states[j]
for t in range(1,T):
    ncost=[INF]*n; npath=[None]*n
    for j in range(n):
        bestc=None; bestp=None
        for i in range(n):
            cc=cost[i]+tc[i][j]+ec[j][obs[t]]
            pp=path[i]+states[j]
            if bestc is None or cc<bestc or (cc==bestc and pp<bestp):
                bestc=cc; bestp=pp
        ncost[j]=bestc; npath[j]=bestp
    cost=ncost; path=npath
print('best cost for terminal',cost[terminal])
print('path',path[terminal])
ans=f"{cost[terminal]}|{path[terminal]}"
print('ANSWER',ans)
open('scratch/archive/rec18_1_answer.txt','w').write(ans)
