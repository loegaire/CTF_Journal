import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
words=set()
for w in open('/usr/share/dict/words',errors='ignore'):
    w=w.strip().lower()
    if w.isalpha(): words.add(w)
try:
    import wordfreq
    for w in wordfreq.top_n_list('en',100000):
        w=w.lower()
        if w.isalpha() and w.isascii(): words.add(w)
except Exception as e: print('wf',e)
words={w for w in words if len(w)>=1}
maxlen=max(len(w) for w in words)
by_first={}
for w in words: by_first.setdefault(w[0],[]).append(w)
pat=[0,1,2,3,4,4,5,6,7,1,8,9,5,3,10,6,7,9,4,6,4,2,11,5,6,7,8]
N=len(pat)
# fixed: 0=b,1=y,2=p,3=a,4=s,9=u
base={0:'b',1:'y',2:'p',3:'a',4:'s',9:'u'}
sols=[]
def dfs(i, mp, segs, used):
    if len(sols)>2000: return
    if i==N:
        sols.append((''.join(segs), dict(mp)))
        return
    # try word of length L
    for L in range(1, min(N-i, maxlen)+1):
        # check consistency
        cl=[pat[i+k] for k in range(L)]
        # all classes in this word must be consistent with mp
        ok=True
        local={}
        for k,c in enumerate(cl):
            if c in mp:
                continue
            local.setdefault(c,None)
        # iterate candidate words of length L
        # choose first letter options
        c0=cl[0]
        if c0 in mp:
            cands=[w for w in by_first.get(mp[c0],()) if len(w)==L]
        else:
            cands=[w for w in words if len(w)==L]  # slow; pre-index
        break
    return
# Pre-index words by (length, pattern-expression) approach: just iterate words by length
bylen={}
for w in words: bylen.setdefault(len(w),[]).append(w)
for L in bylen: bylen[L]=list(bylen[L])
def consistent(w, cl, mp):
    loc=dict(mp); used=set(mp.values())
    for ch,c in zip(w,cl):
        if c in loc:
            if loc[c]!=ch: return None
        else:
            if ch in used: return None
            loc[c]=ch; used.add(ch)
    return loc
def dfs2(i, mp, segs):
    if len(sols)>500: return
    if i==N:
        sols.append(' '.join(segs)); return
    for L in range(1, min(N-i, maxlen)+1):
        cl=[pat[i+k] for k in range(L)]
        # candidate words: filter by known positions
        cand=bylen.get(L,())
        for w in cand:
            if len(w)!=L: continue
            loc=consistent(w, cl, mp)
            if loc is None: continue
            dfs2(i+L, loc, segs+[w])
            if len(sols)>500: return
dfs2(0, dict(base), [])
print('solutions',len(sols))
for s in sols[:100]: print(s)
