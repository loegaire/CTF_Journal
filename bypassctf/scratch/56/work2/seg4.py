import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
common=[w.lower() for w in wordfreq.top_n_list('en',15000) if w.isascii() and w.isalpha() and len(w)>=3]
ws=set(common)
bylen={}
for w in ws: bylen.setdefault(len(w),[]).append(w)
print('common words',len(ws))
suf=[5,6,7,1,8,9,5,3,10,6,7,9,4,6,4,2,11,5,6,7,8]
N=len(suf)
base={1:'y',9:'u',3:'a',4:'s',2:'p'}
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
    if len(sols)>=300: return
    if i==N:
        sols.append(' '.join(segs)); return
    for L in range(3, min(N-i, 12)+1):
        cl=suf[i:i+L]
        w0=mp.get(cl[0])
        for w in bylen.get(L,()):
            if w0 and w[0]!=w0: continue
            loc=consistent(w, cl, mp)
            if loc is None: continue
            dfs(i+L, loc, segs+[w])
            if len(sols)>=300: return
dfs(0, dict(base), [])
print('solutions',len(sols))
for s in sols[:80]: print(s)
