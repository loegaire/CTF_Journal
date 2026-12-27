import sys
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat)
words=set()
for line in open('/usr/share/dict/words',errors='ignore'):
    w=line.strip().lower()
    if w.isascii() and w.isalpha(): words.add(w)
for line in open('/home/thinh/.local/share/seclists/Miscellaneous/Words/Moby-Project/Moby-Words-II/SINGLE.TXT',errors='ignore'):
    w=line.strip().lower()
    if w.isascii() and w.isalpha() and len(w)<=14: words.add(w)
print('vocab',len(words), flush=True)
bylen=defaultdict(list)
for w in words:
    if 2<=len(w)<=14: bylen[len(w)].append(w)
def run(prefix):
    assign=[None]*14
    for c,ch in zip(range(len(prefix)), prefix): assign[c]=ch
    front={(len(prefix), tuple(assign)): (prefix,)}
    sols=[]
    for step in range(10):
        nxt={}
        for (i,asg),path in front.items():
            used=set(x for x in asg if x)
            for L in range(2, min(N-i, 14)+1):
                for w in bylen[L]:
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
        if done:
            for k,v in list(done.items())[:20]: print('  SOL:', ' '.join(v))
            sols+=list(done.values())
        print('step',step,'states',len(front),'done',len(done), flush=True)
        if len(front)>300000: print('too many'); break
        if not front: break
    return sols
print('== prefix bypassed')
run('bypassed')
