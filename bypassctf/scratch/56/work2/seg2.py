import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
words=set()
for w in open('/usr/share/dict/words',errors='ignore'):
    w=w.strip().lower()
    if w.isalpha() and len(w)>=3: words.add(w)
try:
    import wordfreq
    for w in wordfreq.top_n_list('en',60000):
        w=w.lower()
        if w.isalpha() and w.isascii() and len(w)>=3: words.add(w)
except Exception as e: print('wf',e)
words={w for w in words if len(w)>=3}
bylen={}
for w in words: bylen.setdefault(len(w),[]).append(w)
pat=[0,1,2,3,4,4,5,6,7,1,8,9,5,3,10,6,7,9,4,6,4,2,11,5,6,7,8]
N=len(pat)
base={0:'b',1:'y',2:'p',3:'a',4:'s',9:'u'}
def consistent(w, cl, mp):
    loc=dict(mp); used=set(mp.values())
    for ch,c in zip(w,cl):
        if c in loc:
            if loc[c]!=ch: return None
        else:
            if ch in used: return None
            loc[c]=ch; used.add(ch)
    return loc
sols=[]
def dfs(i, mp, segs):
    if len(sols)>=100000: return
    if i==N:
        sols.append(' '.join(segs)); return
    # word
    for L in range(3, min(N-i, 20)+1):
        cl=[pat[i+k] for k in range(L)]
        # skip if a fixed-known position conflict is impossible quickly: none
        for w in bylen.get(L,()):
            loc=consistent(w, cl, mp)
            if loc is None: continue
            dfs(i+L, loc, segs+[w])
            if len(sols)>=100000: return
    # separator '_' at position i (single char)
    c=pat[i]
    if c not in mp:
        loc=dict(mp)
        if '_' not in loc.values():
            loc[c]='_'
            dfs(i+1, loc, segs+['_'])
    elif mp[c]=='_':
        dfs(i+1, mp, segs+['_'])
dfs(0, dict(base), [])
print('solutions',len(sols))
# dedupe by structure, print those where all letter-words len>=4 or so
import re
good=[s for s in sols if all(len(t)>=3 for t in s.split(' '))]
print('good',len(good))
for s in good[:80]: print(s)
