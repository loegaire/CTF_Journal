import math, random, glob
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
NC=14
files=['/tmp/pp.txt','/tmp/md.txt','/tmp/tow.txt']+glob.glob('/tmp/gb_*.txt')
text=[]
for f in files:
    t=open(f,errors='ignore').read().lower()
    text.append(''.join(c for c in t if 'a'<=c<='z'))
text=''.join(text)
print('corpus',len(text), flush=True)
NG=5
cnt=[None]+[defaultdict(lambda: defaultdict(int)) for _ in range(NG)]
for i in range(NG-1, len(text)):
    for k in range(1,NG+1):
        cnt[k][text[i-k+1:i] if k>1 else ''][text[i]]+=1
tot=[None]+[{c:sum(v.values()) for c,v in cnt[k].items()} for k in range(1,NG+1)]
print('counts built', flush=True)
def logp(ctx,ch):
    # ctx: last up to 4 chars
    for k in range(NG,0,-1):
        key=ctx[-(k-1):] if k>1 else ''
        c=cnt[k].get(key)
        if c:
            p=(c.get(ch,0)/(tot[k][key]))
            if p>0:
                return math.log(p)+ (NG-k)*(-1.5)
    return math.log(1e-9)
def score(mp):
    s=''.join(mp[c] for c in pat)
    sc=0.0
    for i in range(len(s)):
        ctx=s[max(0,i-4):i]
        sc+=logp(ctx, s[i])
    return sc
AL=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'bypas']
best=(None,-1e9)
random.seed(7)
import time
t0=time.time()
for rest in range(5000):
    if time.time()-t0>900: break
    mp=[None]*NC
    for k,ch in zip(range(5),'bypas'): mp[k]=ch
    free=random.sample(AL,NC-5)
    for k in range(5,NC): mp[k]=free[k-5]
    cur=score(mp); T=1.2
    for it in range(8000):
        i,j=random.sample(range(5,NC),2)
        mp[i],mp[j]=mp[j],mp[i]
        new=score(mp)
        if new>=cur or random.random()<math.exp((new-cur)/T): cur=new
        else: mp[i],mp[j]=mp[j],mp[i]
        T*=0.9996
        if T<0.03: T=0.03
    if cur>best[1]:
        best=(list(mp),cur)
        print('restart',rest,round(cur,1),''.join(mp),'->',''.join(mp[c] for c in pat), flush=True)
