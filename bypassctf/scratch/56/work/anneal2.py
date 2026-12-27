import sys, math, random
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict, Counter

pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
NC=14
top=[w.lower() for w in wordfreq.top_n_list('en', 30000) if w.isascii() and w.isalpha()]
big=defaultdict(Counter); tri=defaultdict(Counter); uni=Counter()
# build corpus: sequences of words joined by _
random.seed(0)
chunk='_'.join(top)
s='^'+chunk+'_'
for i in range(len(s)):
    c=s[i]; p1=s[i-1] if i>=1 else '^'; p2=s[i-2] if i>=2 else '^'
    tri[(p2,p1)][c]+=1; big[p1][c]+=1; uni[c]+=1
tot_tri={k:sum(v.values()) for k,v in tri.items()}
tot_big={k:sum(v.values()) for k,v in big.items()}
tot_uni=sum(uni.values())
def score(mp):
    st=''.join(mp[c] for c in pat)
    sc=0.0
    for i,ch in enumerate(st):
        p1=st[i-1] if i>=1 else '^'; p2=st[i-2] if i>=2 else '^'
        t=tri.get((p2,p1))
        if t and t.get(ch,0)>0:
            sc+=math.log((t[ch]+0.05)/(tot_tri[(p2,p1)]+0.05*30))
        else:
            b=big.get(p1)
            if b and b.get(ch,0)>0:
                sc+=math.log((b[ch]+0.05)/(tot_big[p1]+0.05*30))-2
            else:
                sc+=math.log((uni.get(ch,0)+0.05)/(tot_uni+0.05*30))-8
    return sc
ALPHA=[c for c in 'abcdefghijklmnopqrstuvwxyz_']
fixed={0:'b',1:'y',2:'p',3:'a',4:'s'}
rest=[c for c in 'abcdefghijklmnopqrstuvwxyz_' if c not in fixed.values()]
best=(None,-1e9)
random.seed(2)
for restart in range(80):
    free=random.sample(rest, NC-5)
    mp=[None]*NC
    for k,v in fixed.items(): mp[k]=v
    for i,c in enumerate(range(5,NC)): mp[c]=free[i]
    cur=score(mp); T=2.0
    for it in range(5000):
        i,j=random.sample(range(5,NC),2)
        mp[i],mp[j]=mp[j],mp[i]
        new=score(mp)
        if new>=cur or random.random()<math.exp((new-cur)/T): cur=new
        else: mp[i],mp[j]=mp[j],mp[i]
        T*=0.9985
    if cur>best[1]:
        best=(list(mp),cur)
        print('restart',restart,'score',round(cur,1), ''.join(mp))
        print('   text:', ''.join(mp[c] for c in pat), flush=True)
