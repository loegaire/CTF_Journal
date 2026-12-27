import sys
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import wordfreq
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
top=wordfreq.top_n_list('en', 60000)
words=set(w.lower() for w in top if w.isascii() and w.isalpha() and 2<=len(w)<=14)
words |= {'a','i'}
bylen=defaultdict(list)
for w in words: bylen[len(w)].append(w)
front={(0, (None,)*14): ()}
sols=[]
for step in range(14):
    nxt={}
    for (i,asg),path in front.items():
        used=set(x for x in asg if x)
        # underscore option
        c=pat[i]
        if asg[c] is None and '_' not in used:
            na=list(asg); na[c]='_'
            key=(i+1, tuple(na)); nxt.setdefault(key, path+('_',))
        elif asg[c]=='_':
            key=(i+1, asg); nxt.setdefault(key, path+('_',))
        for L in range(1, min(N-i, 14)+1):
            if L==1 and not (i<0): pass
            for w in bylen.get(L,()):
                ok=True; na=list(asg)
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
    done={k:v for k,v in front.items() if k[0]==N}
    print('step',step,'states',len(front),'done',len(done), flush=True)
    for k,v in list(done.items())[:40]: print('  SOL:', ' '.join(v))
    if len(front)>600000: print('too many'); break
    if not front: break
