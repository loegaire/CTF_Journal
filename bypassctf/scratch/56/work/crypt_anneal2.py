exec(open('crypt_anneal.py').read().split('def score')[0])
import itertools
def score(mp):
    s=''.join(mp[c] for c in pat)
    sc=0.0
    for i in range(len(s)):
        ctx=('^^^'+s[:i])[-3:]
        sc+=logp(ctx, s[i])
    return sc
AL=[c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in 'bypas']
best=(None,-1e9)
random.seed(1)
for rest in range(60):
    mp=[None]*NC
    for k,ch in zip(range(5),'bypas'): mp[k]=ch
    free=random.sample(AL,NC-5)
    for k in range(5,NC): mp[k]=free[k-5]
    cur=score(mp); T=1.5
    for it in range(15000):
        i,j=random.sample(range(5,NC),2)
        mp[i],mp[j]=mp[j],mp[i]
        new=score(mp)
        if new>=cur or random.random()<math.exp((new-cur)/T): cur=new
        else: mp[i],mp[j]=mp[j],mp[i]
        T*=0.9997
        if T<0.05: T=0.05
    if cur>best[1]:
        best=(list(mp),cur)
        print('restart',rest,round(cur,1),''.join(mp),'->',''.join(mp[c] for c in pat), flush=True)
