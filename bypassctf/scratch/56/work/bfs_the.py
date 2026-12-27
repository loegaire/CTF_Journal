import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
top=wordfreq.top_n_list('en', 30000)
words=set(w.lower() for w in top if w.isascii() and w.isalpha() and 2<=len(w)<=14)
bylen=defaultdict(list)
for w in words: bylen[len(w)].append(w)
asg=[None]*14
for c,ch in zip(range(8),'bypasteh'): asg[c]=ch
front={(8, tuple(asg)): ('bypassthe',)}
sols=[]
for step in range(8):
    nxt={}
    for (i,a),path in front.items():
        used=set(x for x in a if x)
        for L in range(2, min(N-i,14)+1):
            for w in bylen[L]:
                ok=True; na=list(a)
                for k,ch in enumerate(w):
                    c=pat[i+k]
                    if na[c] is not None:
                        if na[c]!=ch: ok=False; break
                    elif ch in used: ok=False; break
                    else: na[c]=ch; used.add(ch)
                if not ok: continue
                key=(i+L, tuple(na))
                if key not in nxt: nxt[key]=path+(w,)
    front=nxt
    done=[v for k,v in front.items() if k[0]==N]
    print('step',step,'states',len(front),'done',len(done), flush=True)
    for d in done[:20]: print('  SOL:',' '.join(d))
    sols+=done
    if not front: break
