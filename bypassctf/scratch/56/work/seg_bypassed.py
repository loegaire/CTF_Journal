import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
top=wordfreq.top_n_list('en', 20000)
words=set(w.lower() for w in top if w.isascii() and w.isalpha() and 4<=len(w)<=14)
bylen=defaultdict(list)
for w in words: bylen[len(w)].append(w)
sols=[]; nodes=[0]
def dfs(i, assign, used, path):
    nodes[0]+=1
    if i==N: sols.append(list(path)); return
    # underscore token
    c=pat[i]
    if c not in assign and '_' not in used:
        assign[c]='_'; used.add('_'); path.append('_')
        dfs(i+1, assign, used, path)
        path.pop(); used.discard('_'); del assign[c]
    elif assign.get(c)=='_':
        path.append('_'); dfs(i+1, assign, used, path); path.pop()
    for L in range(4, min(N-i, 14)+1):
        for w in bylen[L]:
            ok=True; new={}
            for k,ch in enumerate(w):
                c=pat[i+k]; a=assign.get(c)
                if a is not None:
                    if a!=ch: ok=False; break
                elif ch in used: ok=False; break
                else:
                    if c in new and new[c]!=ch: ok=False; break
                    new[c]=ch
            if not ok: continue
            for c,ch in new.items(): assign[c]=ch; used.add(ch)
            path.append(w); dfs(i+L, assign, used, path); path.pop()
            for c,ch in new.items(): del assign[c]; used.discard(ch)
# prefix "bypassed": classes 0..4 = b,y,p,a,s ; 5=e='e'; 6=x='d'? wait positions 7,8 are classes pat[6]=5(e), pat[7]=6(x)
assign={0:'b',1:'y',2:'p',3:'a',4:'s',5:'e',6:'d'}; used=set('bypased')
print('start', flush=True)
dfs(8, assign, used, ['bypassed'])
print('nodes',nodes[0],'solutions',len(sols), flush=True)
for s in sols[:60]: print(' '.join(s))
