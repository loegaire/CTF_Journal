import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
top=wordfreq.top_n_list('en', 25000)
words=set(w.lower() for w in top if w.isascii() and w.isalpha())
print('vocab',len(words), flush=True)
bylen=defaultdict(list)
for w in words:
    if 2<=len(w)<=12: bylen[len(w)].append(w)
sols=[]
cnt=[0]
def dfs(i, assign, used, path):
    if i==N:
        sols.append(list(path)); return
    for L in range(2, min(N-i, 12)+1):
        for w in bylen[L]:
            ok=True; new={}
            for k,ch in enumerate(w):
                c=pat[i+k]
                if c in assign:
                    if assign[c]!=ch: ok=False; break
                elif ch in used: ok=False; break
                else:
                    if c in new and new[c]!=ch: ok=False; break
                    new[c]=ch
            if not ok: continue
            for c,ch in new.items(): assign[c]=ch; used.add(ch)
            path.append(w); dfs(i+L, assign, used, path); path.pop()
            for c,ch in new.items(): del assign[c]; used.discard(ch)
assign={0:'b',1:'y',2:'p',3:'a',4:'s'}; used=set('bypas')
dfs(6, assign, used, ['bypass'])
print('solutions', len(sols), flush=True)
for s in sols[:100]: print(' '.join(s))
