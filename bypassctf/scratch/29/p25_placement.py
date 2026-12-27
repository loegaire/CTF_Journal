import json
j=json.load(open('rec12_art1_0_placement.json'))
N=len(j['sites'])
P=j['placement']; I=j['interaction']; D=j['distance']
allow=[[s for s in range(N) if P[i][s] is not None] for i in range(N)]
best=None; best_count=0; best_assign=None
assign=[-1]*N
def dfs(i, used, cost):
    global best,best_count,best_assign
    if i==N:
        if best is None or cost<best:
            best=cost; best_count=1; best_assign=assign[:]
        elif cost==best:
            best_count+=1
        return
    for s in allow[i]:
        if used>>s & 1: continue
        c=cost+P[i][s]
        for k in range(i):
            c+=I[k][i]*D[assign[k]][s]
        assign[i]=s
        dfs(i+1, used|(1<<s), c)
dfs(0,0,0)
print("min cost",best,"number of optima",best_count,"assignment",best_assign)
ans=",".join(map(str,best_assign))+"|"+str(best)
print("ANSWER:",ans)
open('p25_placement_ans.txt','w').write(ans)
# verify cost
a=best_assign
c=sum(P[i][a[i]] for i in range(N))+sum(I[i][k]*D[a[i]][a[k]] for i in range(N) for k in range(i+1,N))
print("verify cost",c)
