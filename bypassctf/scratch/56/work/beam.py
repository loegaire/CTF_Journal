import sys, math
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict

pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat); NC=14
vocab={}
for w in wordfreq.top_n_list('en', 30000):
    w=w.lower()
    if w.isascii() and w.isalpha(): vocab[w]=wordfreq.zipf_frequency(w,'en')
print('vocab',len(vocab), flush=True)
bylen=defaultdict(list)
for w,z in vocab.items():
    if 2<=len(w)<=14: bylen[len(w)].append((w,z))
for k in bylen: bylen[k].sort(key=lambda t:-t[1])
toks=[(w,z) for w,z in vocab.items() if 2<=len(w)<=14]
toks.sort(key=lambda t:-t[1])

def expand(state):
    i, assign, used, path, sc = state
    out=[]
    L=N-i
    for w,z in toks:
        if len(w)>L: continue
        ok=True
        new={}
        for k,ch in enumerate(w):
            c=pat[i+k]
            a=assign[c]
            if a is not None:
                if a!=ch: ok=False; break
            else:
                if ch in used: ok=False; break
                if c in new and new[c]!=ch: ok=False; break
                new[c]=ch
        if not ok: continue
        na=list(assign); nu=set(used)
        for c,ch in new.items(): na[c]=ch; nu.add(ch)
        out.append((i+len(w), tuple(na), frozenset(nu), path+(w,), sc+z))
    # underscore option
    c=pat[i]
    if assign[c] is None and '_' not in used:
        na=list(assign); na[c]='_'
        out.append((i+1, tuple(na), frozenset(used|{'_'}), path+('_',), sc+5.0))
    elif assign[c]=='_':
        out.append((i+1, assign, frozenset(used), path+('_',), sc+5.0))
    return out

init=(6, tuple([None]*NC), frozenset('bypas'), ('bypass',), 20.0)
assign0=list(init[1])
for c,ch in zip([0,1,2,3,4],'bypas'): assign0[c]=ch
init=(6, tuple(assign0), frozenset('bypas'), ('bypass',), 20.0)
states={ (init[0], init[1]): init }
import heapq
beam=[init]
for step in range(8):
    nxt=[]
    for st in beam[:3000]:
        if st[0]==N:
            nxt.append(st); continue
        nxt.extend(expand(st))
    # dedupe by (i, assign, path?) keep best score
    best={}
    for st in nxt:
        if st[0]==N:
            key=('DONE', st[3])
        else:
            key=(st[0], st[1])
        if key not in best or st[4]>best[key][4]: best[key]=st
    beam=sorted(best.values(), key=lambda s:-s[4])[:4000]
    done=[s for s in beam if s[0]==N]
    print('step',step,'states',len(beam),'done',len(done), flush=True)
    if done:
        for s in sorted(done,key=lambda s:-s[4])[:20]:
            print(round(s[4],1), ' '.join(s[3]))
        break
    if not beam: break
for s in beam[:10]:
    print('top', round(s[4],1), s[3], 'assign', s[1])
