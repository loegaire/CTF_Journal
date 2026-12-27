import sys, math, random
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict, Counter

pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
NC=14
# build char trigram model from top words (with underscore boundaries)
top=wordfreq.top_n_list('en', 40000)
tri=defaultdict(Counter); bi=defaultdict(Counter); uni=Counter()
for w in top:
    w=w.lower()
    if not (w.isalpha() and w.isascii()): continue
    s='^'+w+'_'
    for i in range(len(s)):
        c=s[i]; p1=s[i-1] if i>=1 else '^'; p2=s[i-2] if i>=2 else '^'
        tri[(p2,p1)][c]+=1; bi[p1][c]+=1; uni[c]+=1
def logp(prev2, prev1, c, V=200000, alpha=0.1):
    t=tri.get((prev2,prev1))
    if t:
        tot=sum(t.values())
        return math.log((t.get(c,0)+alpha)/(tot+alpha*40))
    b=bi.get(prev1)
    if b:
        tot=sum(b.values())
        return math.log((b.get(c,0)+alpha)/(tot+alpha*40)) - 3
    return math.log((uni.get(c,0)+alpha)/(sum(uni.values())+alpha*40)) - 6

def score(mp):
    s=''.join(mp[c] for c in pat)
    sc=0.0
    for i,ch in enumerate(s):
        p1=s[i-1] if i>=1 else '^'; p2=s[i-2] if i>=2 else '^'
        sc+=logp(p2,p1,ch)
    return sc

ALPHA=list('abcdefghijklmnopqrstuvwxyz_')
random.seed(1)
best=(None,-1e9)
for restart in range(60):
    perm=random.sample(ALPHA, NC)
    mp=list(perm)
    cur=score(mp)
    T=3.0
    for it in range(4000):
        i,j=random.sample(range(NC),2)
        mp[i],mp[j]=mp[j],mp[i]
        new=score(mp)
        if new>=cur or random.random()<math.exp((new-cur)/T):
            cur=new
        else:
            mp[i],mp[j]=mp[j],mp[i]
        T*=0.999
    if cur>best[1]:
        best=(list(mp),cur)
        print('restart',restart,'score',round(cur,1), ''.join(mp))
        print('   text:', ''.join(mp[c] for c in pat), flush=True)
