import math, glob
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
files=['/tmp/pp.txt','/tmp/md.txt','/tmp/tow.txt']+glob.glob('/tmp/gb_*.txt')
text=[]
for f in files:
    t=open(f,errors='ignore').read().lower()
    text.append(''.join(c for c in t if 'a'<=c<='z'))
text=''.join(text)
NG=5
cnt=[None]+[defaultdict(lambda: defaultdict(int)) for _ in range(NG)]
for i in range(NG-1, len(text)):
    for k in range(1,NG+1):
        cnt[k][text[i-k+1:i] if k>1 else ''][text[i]]+=1
tot=[None]+[{c:sum(v.values()) for c,v in cnt[k].items()} for k in range(1,NG+1)]
def logp(ctx,ch):
    for k in range(NG,0,-1):
        key=ctx[-(k-1):] if k>1 else ''
        c=cnt[k].get(key)
        if c:
            p=c.get(ch,0)/tot[k][key]
            if p>0: return math.log(p)+(NG-k)*(-1.5)
    return math.log(1e-9)
fixed={0:'b',1:'y',2:'p',3:'a',4:'s',5:'t',6:'h',7:'e'}
AL=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'bypasteh']
def build(a8,a9,a10,a11,a12,a13):
    mp=dict(fixed); mp.update({8:a8,9:a9,10:a10,11:a11,12:a12,13:a13})
    return ''.join(mp[c] for c in pat)
def s1(a8,a9,a10,a11):
    s=list(build(a8,a9,a10,a11,'z','z'))  # 12,13 don't appear before index21
    sc=0.0
    for i in range(9,21):
        sc+=logp(''.join(s[max(0,i-4):i]), s[i])
    return sc
def s2(a9,a10,a12,a13):
    s=list(build('q','q','q','q',a12,a13))  # only need indices 17..26
    s[17]=a10; s[10]=a9; s[26]=a9
    sc=0.0
    for i in range(21,27):
        sc+=logp(''.join(s[max(0,i-4):i]), s[i])
    return sc
S2={}
for a9 in AL:
    for a10 in AL:
        if a10==a9: continue
        for a12 in AL:
            if a12 in (a9,a10): continue
            for a13 in AL:
                if a13 in (a9,a10,a12): continue
                S2[(a9,a10,a12,a13)]=s2(a9,a10,a12,a13)
print('S2',len(S2), flush=True)
import heapq
best=[]
for a8 in AL:
    for a9 in AL:
        if a9==a8: continue
        for a10 in AL:
            if a10 in (a8,a9): continue
            for a11 in AL:
                if a11 in (a8,a9,a10): continue
                v1=s1(a8,a9,a10,a11)
                for a12 in AL:
                    if a12 in (a8,a9,a10,a11): continue
                    for a13 in AL:
                        if a13 in (a8,a9,a10,a11,a12): continue
                        v=v1+S2[(a9,a10,a12,a13)]
                        if len(best)<30 or v>best[0][0]:
                            heapq.heappush(best,(v,a8,a9,a10,a11,a12,a13))
                            if len(best)>30: heapq.heappop(best)
for v,a8,a9,a10,a11,a12,a13 in sorted(best, reverse=True):
    print(round(v,1), build(a8,a9,a10,a11,a12,a13))
