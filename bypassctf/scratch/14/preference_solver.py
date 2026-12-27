import re, json, itertools
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_025.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
LP=j['left_preferences']; RP=j['right_preferences']; C=j['costs']
n=len(LP)
rankL=[[0]*n for _ in range(n)]; rankR=[[0]*n for _ in range(n)]
for i in range(n):
    for pos,r in enumerate(LP[i]): rankL[i][r]=pos
for r in range(n):
    for pos,i in enumerate(RP[r]): rankR[r][i]=pos
# check preferences are permutations
assert all(sorted(p)==list(range(n)) for p in LP+RP)
best=None; nstable=0; bests=[]
cost_sum_min=None
for perm in itertools.permutations(range(n)):
    inv=[0]*n
    for i,r in enumerate(perm): inv[r]=i
    stable=True
    for i in range(n):
        cur=perm[i]; rl_cur=rankL[i][cur]
        for r in range(n):
            if r==cur: continue
            if rankL[i][r] < rl_cur and rankR[r][i] < rankR[r][inv[r]]:
                stable=False; break
        if not stable: break
    if not stable: continue
    nstable+=1
    cost=sum(C[i][perm[i]] for i in range(n))
    vec=tuple(perm)
    if best is None or cost<best[0] or (cost==best[0] and vec<best[1]):
        best=(cost,vec)
print("nstable",nstable,"best",best)
ans=f"{best[0]}|{','.join(map(str,best[1]))}"
print("answer",ans)
open('preference_answer.txt','w').write(ans)
