import math, random, re
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
NC=14
text=''
for f in ['/tmp/pp.txt','/tmp/md.txt','/tmp/tow.txt']:
    t=open(f,errors='ignore').read().lower()
    text+=''.join(c for c in t if 'a'<=c<='z')
print('corpus letters',len(text))
NG=4
cnt={k:defaultdict(lambda: defaultdict(int)) for k in range(1,NG+1)}
for i in range(NG-1, len(text)):
    for k in range(1,NG+1):
        ctx=text[i-k+1:i] if k>1 else ''
        cnt[k][ctx][text[i]]+=1
tot={k:{c:sum(v.values()) for c,v in cnt[k].items()} for k in cnt}
disc=0.75
def logp(ctx,ch):
    # ctx = up to NG-1 chars
    c=cnt[NG].get(ctx)
    if c:
        t=tot[NG][ctx]
        p=(c.get(ch,0)-disc)/(t)+ (disc*len(c)/t)*backoff(ctx[1:],ch) if False else None
    # simple stupid backoff
    lam=0.4
    c4=cnt[4].get(ctx); t4=tot[4].get(ctx,0)
    p4=(c4.get(ch,0)+0.0)/t4 if t4 else 0
    c3=cnt[3].get(ctx[-3:]); t3=tot[3].get(ctx[-3:],0)
    p3=(c3.get(ch,0))/t3 if t3 else 0
    c2=cnt[2].get(ctx[-2:]); t2=tot[2].get(ctx[-2:],0)
    p2=(c2.get(ch,0))/t2 if t2 else 0
    c1=cnt[1].get(ctx[-1:]); t1=tot[1].get(ctx[-1:],0)
    p1=(c1.get(ch,0))/t1 if t1 else 0
    p=0.0
    for pr in (p4,0.4*p3,0.16*p2,0.064*p1,1e-9):
        if pr>0: p=pr; break
    return math.log(p+1e-12)

def score(mp):
    s=''.join(mp[c] for c in pat)
    sc=0.0
    for i in range(len(s)):
        ctx=('^^^'+s[:i])[-3:]
        sc+=logp(ctx, s[i])
    return sc
AL='abcdefghijklmnopqrstuvwxyz'
best=(None,-1e9)
random.seed(0)
for rest in range(40):
    perm=random.sample(AL,NC)
    mp=list(perm); cur=score(mp); T=2.0
    for it in range(20000):
        i,j=random.sample(range(NC),2)
        mp[i],mp[j]=mp[j],mp[i]
        new=score(mp)
        if new>=cur or random.random()<math.exp((new-cur)/T): cur=new
        else: mp[i],mp[j]=mp[j],mp[i]
        T*=0.9997
        if T<0.05: T=0.05
    if cur>best[1]:
        best=(list(mp),cur)
        print('restart',rest,round(cur,1),''.join(mp),'->',''.join(mp[c] for c in pat), flush=True)
