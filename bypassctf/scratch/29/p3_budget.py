import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, numpy as np
from chainlib import parse_record
plain=open('chunk2_plain.bin','rb').read()
title,arts=parse_record(2,plain)
obs=arts[1]['obs'][0]['json']
items=obs['items']; B=obs['budgets']
n=len(items)
print("items",n,"budgets",B)
INF=-10**9
# suffix dp: dp[i][c1,c2,c3] = max value using items i..n-1 within caps
B1,B2,B3=B
S=(B1+1,B2+1,B3+1)
dp=[None]*(n+1)
dp[n]=np.full(S, 0, dtype=np.int16)
for i in range(n-1,-1,-1):
    it=items[i]; c1,c2,c3=it['costs']; v=it['value']
    cur=dp[i+1].copy()
    if c1<=B1 and c2<=B2 and c3<=B3:
        # for states with cap>=cost: cur[c]=max(dp_next[c], dp_next[c-cost]+v)
        shifted = dp[i+1][:B1+1-c1, :B2+1-c2, :B3+1-c3].astype(np.int32) + v
        tgt = cur[c1:, c2:, c3:]
        np.maximum(tgt, np.clip(shifted, -30000, 30000).astype(np.int16), out=tgt)
    dp[i]=cur
best=int(dp[0][B1,B2,B3])
print("best value", best)
# reconstruct lexicographically smallest sorted selected-ID list: greedy take if feasible
caps=[B1,B2,B3]; sel=[]; rem=best
for i in range(n):
    it=items[i]; c=it['costs']; v=it['value']
    c1,c2,c3=caps
    if c1>=c[0] and c2>=c[1] and c3>=c[2]:
        after=int(dp[i+1][c1-c[0], c2-c[1], c3-c[2]])
        if v + after == rem:
            sel.append(it['id']); caps=[c1-c[0],c2-c[1],c3-c[2]]; rem-=v
ans=f"{best}|"+",".join(sel)
print("answer:", ans)
open('p3_budget_ans.txt','w').write(ans)
# checks
tot=[sum(items[j]['costs'][k] for j in range(n) if items[j]['id'] in sel) for k in range(3)]
print("costs",tot,"<= budgets",B, "sum value", sum(it['value'] for it in items if it['id'] in sel))
