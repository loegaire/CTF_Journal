import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict
top_seq=list('bypassexdtuveawx')+list('dvsxsfgexdu')
top=[18,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10]  # placeholder
# canonical class ids: assign ids by first appearance for each ordering
def ids(seq):
    m={}; out=[]
    for c in seq:
        if c not in m: m[c]=len(m)
        out.append(m[c])
    return out
T=list('bypassexdtuveawx'); B=list('dvsxsfgexdu')
orders={
 'TB': T+B,
 'BT': B+T,
 'T+revB': T+B[::-1],
 'revT+B': T[::-1]+B,
 'rev(TB)': (T+B)[::-1],
 'rev(BT)': (B+T)[::-1],
 'interleave_TB': [x for pair in zip(T, B) for x in pair]+T[len(B):],
}
top_w=wordfreq.top_n_list('en', 12000)
words=set(w.lower() for w in top_w if w.isascii() and w.isalpha() and 2<=len(w)<=14)
bylen=defaultdict(list)
for w in words: bylen[len(w)].append(w)
def bfs(seq,label):
    pat=ids(seq); N=len(pat); NC=max(pat)+1
    front={(0,(None,)*NC): ()}
    for step in range(14):
        nxt={}
        for (i,asg),path in front.items():
            used=set(x for x in asg if x)
            c=pat[i]
            if asg[c] is None and '_' not in used:
                na=list(asg); na[c]='_'
                nxt.setdefault((i+1,tuple(na)), path+('_',))
            elif asg[c]=='_':
                nxt.setdefault((i+1,asg), path+('_',))
            for L in range(2, min(N-i,14)+1):
                for w in bylen[L]:
                    ok=True; na=list(asg)
                    for k,ch in enumerate(w):
                        c=pat[i+k]
                        if na[c] is not None:
                            if na[c]!=ch: ok=False; break
                        elif ch in used: ok=False; break
                        else: na[c]=ch; used.add(ch)
                    if not ok: continue
                    nxt.setdefault((i+L,tuple(na)), path+(w,))
        front=nxt
        done=[v for k,v in front.items() if k[0]==N]
        if done:
            print(label,'step',step,'SOLS',len(done), done[:5], flush=True)
            return
        if len(front)>200000 or not front: break
    print(label,'no solution; final states',len(front), flush=True)
for k,v in orders.items():
    bfs(v,k)
