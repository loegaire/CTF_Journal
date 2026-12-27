import json, itertools
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq7_preferences.json'))
LP=d['left_preferences']; RP=d['right_preferences']; C=d['costs']; n=len(LP)
rankL=[[0]*n for _ in range(n)]; rankR=[[0]*n for _ in range(n)]
for i in range(n):
    for pos,r in enumerate(LP[i]): rankL[i][r]=pos
for j in range(n):
    for pos,l in enumerate(RP[j]): rankR[j][l]=pos
stable=[]
for perm in itertools.permutations(range(n)):
    inv=[0]*n
    for l,r in enumerate(perm): inv[r]=l
    ok=True
    for l in range(n):
        cur=perm[l]; rl=rankL[l][cur]
        for r in range(n):
            if r==cur: continue
            if rankL[l][r] < rl and rankR[r][l] < rankR[r][inv[r]]:
                ok=False; break
        if not ok: break
    if ok: stable.append(perm)
print("num stable matchings:",len(stable))
best=None
for perm in stable:
    cost=sum(C[l][perm[l]] for l in range(n))
    key=(cost,perm)
    if best is None or key<best[0]:
        best=(key,perm,cost)
print("best cost",best[2],"perm",best[1])
print("num optimal tie:",sum(1 for perm in stable if sum(C[l][perm[l]] for l in range(n))==best[2]))
ans=f"{best[2]}|"+','.join(map(str,best[1]))
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq7_preference_answer.txt','w').write(ans)
