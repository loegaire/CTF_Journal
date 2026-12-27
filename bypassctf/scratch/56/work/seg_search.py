import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict

pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
classes=sorted(set(pat)); print('classes',len(classes),classes)

# candidate vocabulary: wordfreq top N + dict
words=set()
for w in wordfreq.top_n_list('en', 60000):
    w=w.lower()
    if w.isalpha() and w.isascii(): words.add(w)
for line in open('/usr/share/dict/words',errors='ignore'):
    w=line.strip().lower()
    if w.isalpha() and w.isascii(): words.add(w)
print('vocab',len(words))
bylen=defaultdict(list)
for w in words:
    if 1<=len(w)<=N: bylen[len(w)].append(w)
for k in sorted(bylen): print(k,len(bylen[k]))

# DFS
sols=[]
def dfs(i, assign, used, path):
    if i==N:
        sols.append((list(path), [assign[c] for c in range(14)]))
        return
    for L in range(1, min(N-i, 10)+1):
        for w in bylen[L]:
            ok=True
            new={}
            for k,ch in enumerate(w):
                c=pat[i+k]
                if c in assign:
                    if assign[c]!=ch: ok=False; break
                elif ch in used:
                    ok=False; break
                else:
                    if c in new and new[c]!=ch: ok=False; break
                    if ch in new.values() and new.get(c)!=ch: ok=False; break
                    new[c]=ch
            if not ok: continue
            # apply
            for c,ch in new.items(): assign[c]=ch; used.add(ch)
            path.append(w)
            dfs(i+L, assign, used, path)
            path.pop()
            for c,ch in new.items(): del assign[c]; used.discard(ch)
import sys as _s
_s.setrecursionlimit(10000)
dfs(0, {}, set(), [])
print('total solutions', len(sols))
for p,mp in sols[:50]:
    print(' '.join(p))
