import math, random, sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
NC=14; N=len(pat)
vocab={}
for w in wordfreq.top_n_list('en', 50000):
    w=w.lower()
    if w.isascii() and w.isalpha() and len(w)<=12:
        vocab[w]=wordfreq.zipf_frequency(w,'en')
maxlen=max(len(w) for w in vocab)
words_by_first={}
def dp_score(s):
    # max sum of zipf over segmentation into vocab words; -inf if not fully segmentable
    dp=[-1e9]*(N+1); dp[0]=0.0
    for i in range(N):
        if dp[i]<-1e8: continue
        for L in range(1, min(maxlen, N-i)+1):
            w=s[i:i+L]
            z=vocab.get(w)
            if z is not None:
                v=dp[i]+z
                if v>dp[i+L]: dp[i+L]=v
    return dp[N]
def score(mp):
    s=''.join(mp[c] for c in pat)
    return dp_score(s)
AL='abcdefghijklmnopqrstuvwxyz'
best=(None,-1e9)
random.seed(3)
for rest in range(200):
    mp=random.sample(AL,NC); cur=score(mp); T=1.0
    for it in range(6000):
        i,j=random.sample(range(NC),2)
        mp[i],mp[j]=mp[j],mp[i]
        new=score(mp)
        if new>=cur or random.random()<math.exp((new-cur)/T): cur=new
        else: mp[i],mp[j]=mp[j],mp[i]
        T*=0.999
        if T<0.02: T=0.02
    if cur>best[1]:
        best=(list(mp),cur)
        print('restart',rest,round(cur,1),''.join(mp),'->',''.join(mp[c] for c in pat), flush=True)
