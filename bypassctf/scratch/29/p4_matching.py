import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools
from chainlib import parse_record
plain=open('chunk3_plain.bin','rb').read()
title,arts=parse_record(3,plain)
obs=arts[0]['obs'][0]['json']
LP=obs['left_preferences']; RP=obs['right_preferences']; C=obs['costs']
n=len(LP)
lrank=[[0]*n for _ in range(n)]
for i in range(n):
    for k,r in enumerate(LP[i]): lrank[i][r]=k
rrank=[[0]*n for _ in range(n)]
for j in range(n):
    for k,l in enumerate(RP[j]): rrank[j][l]=k

def stable(m):
    inv=[0]*n
    for i,r in enumerate(m): inv[r]=i
    for i in range(n):
        for r in range(n):
            if r==m[i]: continue
            if lrank[i][r] < lrank[i][m[i]] and rrank[r][i] < rrank[r][inv[r]]:
                return False
    return True

bests=None; bestv=None; count=0
for m in itertools.permutations(range(n)):
    if not stable(m): continue
    count+=1
    v=sum(C[i][m[i]] for i in range(n))
    key=(v, m)
    if bestv is None or key < bestv:
        bestv=key; bests=m
print("stable matchings:", count)
print("best cost", bestv[0], "vector", bests)
ans=f"{bestv[0]}|"+",".join(map(str,bests))
print("ANSWER:", ans)
open('p4_matching_ans.txt','w').write(ans)
