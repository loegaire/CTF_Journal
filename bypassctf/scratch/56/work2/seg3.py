import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
words=set()
for w in open('/usr/share/dict/words',errors='ignore'):
    w=w.strip().lower()
    if w.isalpha() and len(w)>=3: words.add(w)
try:
    import wordfreq
    for w in wordfreq.top_n_list('en',80000):
        w=w.lower()
        if w.isalpha() and w.isascii() and len(w)>=3: words.add(w)
except Exception as e: print('wf',e)
# refuse weird words: keep all but score later
bylen={}
for w in words: bylen.setdefault(len(w),[]).append(w)
print('words',len(words))
suf=[5,6,7,1,8,9,5,3,10,6,7,9,4,6,4,2,11,5,6,7,8]
N=len(suf)
base={1:'y',9:'u',3:'a',4:'s',2:'p'}
sols=[]
import sys as _s
def consistent(w, cl, mp):
    loc=dict(mp); used=set(mp.values())
    for ch,c in zip(w,cl):
        if c in loc:
            if loc[c]!=ch: return None
        else:
            if ch in used: return None
            loc[c]=ch; used.add(ch)
    return loc
def dfs(i, mp, segs):
    if len(sols)>=200: return
    if i==N:
        sols.append(' '.join(segs)); return
    for L in range(3, min(N-i, 14)+1):
        cl=suf[i:i+L]
        c0=cl[0]
        if c0 in mp: w0=mp[c0]
        else: w0=None
        for w in bylen.get(L,()):
            if w0 and w[0]!=w0: continue
            loc=consistent(w, cl, mp)
            if loc is None: continue
            dfs(i+L, loc, segs+[w])
            if len(sols)>=200: return
dfs(0, dict(base), [])
print('solutions',len(sols))
for s in sols[:200]: print(s)
