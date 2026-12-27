import sys, itertools
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
words=set()
for w in wordfreq.top_n_list('en', 80000):
    w=w.lower()
    if w.isalpha() and w.isascii(): words.add(w)
for line in open('/usr/share/dict/words',errors='ignore'):
    w=line.strip().lower()
    if w.isalpha() and w.isascii(): words.add(w)
bylen=defaultdict(list)
for w in words:
    if 2<=len(w)<=N: bylen[len(w)].append(w)
sols=[]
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
# fix word1 = bypass (assign classes 0..5)
assign={0:'b',1:'y',2:'p',3:'a',4:'s'}; used=set('bypas')
dfs(6, assign, used, ['bypass'])
print('solutions', len(sols), flush=True)
for s in sols[:80]: print(' '.join(s))
