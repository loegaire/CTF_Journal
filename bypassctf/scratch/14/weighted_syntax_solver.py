import re, json
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_022.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
syms=j['symbols']; terms=j['terminals']; leaf=j['leaf_costs']; rules=j['rules']; root=j['root']
n=len(terms)
print("n",n,"syms",syms,"root",root)
# check duplicate rules
bykey=defaultdict(list)
for P,L,R,c in rules: bykey[(P,L,R)].append(c)
print("dup rule keys",[(k,v) for k,v in bykey.items() if len(v)>1])
# organize rules by (left,right)
rul=defaultdict(list)
for P,L,R,c in rules: rul[(L,R)].append((P,c))
# DP: dp[i][j][X] = (cost, string)
INF=10**18
dp=[[{} for _ in range(n+1)] for _ in range(n)]
for i in range(n):
    t=terms[i]
    for X in syms:
        dp[i][i+1][X]=(leaf[X][t], f"{X}({t})")
for length in range(2,n+1):
    for i in range(0,n-length+1):
        jj=i+length
        best=dp[i][jj]
        for k in range(i+1,jj):
            left=dp[i][k]; right=dp[k][jj]
            for (L,R),plist in rul.items():
                if L not in left or R not in right: continue
                cl,sl=left[L]; cr,sr=right[R]
                for P,c in plist:
                    tot=cl+cr+c
                    st=f"{P}({sl},{sr})"
                    cur=best.get(P)
                    if cur is None or tot<cur[0] or (tot==cur[0] and st<cur[1]):
                        best[P]=(tot,st)
res=dp[0][n].get(root)
print("opt cost",res[0])
print("tree len",len(res[1]))
print("tree",res[1])
open('weighted_tree.txt','w').write(f"{res[0]}|{res[1]}")
# alternative tie-break checks: is best string among min-cost trees globally? Let's also compute count of min-cost trees and see if unique/min lex heuristically
# Store set of min-cost strings? too many maybe; compute number of min-cost derivations per cell to see ties
