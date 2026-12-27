import math, glob, sys
from collections import defaultdict
pat=[0,1,2,3,4,4,5,6,7,8,9,10,5,3,11,6,7,10,4,6,4,12,13,5,6,7,9]
N=len(pat); NC=14
files=['/tmp/pp.txt','/tmp/md.txt','/tmp/tow.txt']+glob.glob('/tmp/gb_*.txt')
text=[]
for f in files:
    t=open(f,errors='ignore').read().lower()
    text.append(''.join(c for c in t if 'a'<=c<='z'))
text=''.join(text)
NG=5
cnt=[None]+[defaultdict(lambda: defaultdict(int)) for _ in range(NG)]
for i in range(NG-1, len(text)):
    for k in range(1,NG+1):
        cnt[k][text[i-k+1:i] if k>1 else ''][text[i]]+=1
tot=[None]+[{c:sum(v.values()) for c,v in cnt[k].items()} for k in range(1,NG+1)]
cache={}
def logp(ctx,ch):
    key=(ctx,ch)
    v=cache.get(key)
    if v is not None: return v
    v=math.log(1e-9)
    for k in range(NG,0,-1):
        key2=ctx[-(k-1):] if k>1 else ''
        c=cnt[k].get(key2)
        if c:
            p=c.get(ch,0)/tot[k][key2]
            if p>0:
                v=math.log(p)+(NG-k)*(-1.5); break
    cache[key]=v
    return v
AL='abcdefghijklmnopqrstuvwxyz'
def beam_run(fixed, K=3000):
    # state: (score, assign tuple of 14 chars or '', s: string)
    asg=['']*NC
    for c,ch in fixed.items(): asg[c]=ch
    states=[(0.0, tuple(asg), '')]
    for i in range(N):
        c=pat[i]
        nxt=[]
        for sc,asg,st in states:
            a=asg[c]
            if a:
                s=st+a
                nsc=sc+logp(s[max(0,i-4):i], a)
                nxt.append((nsc, asg, s))
            else:
                used=set(x for x in asg if x)
                for ch in AL:
                    if ch in used: continue
                    na=list(asg); na[c]=ch
                    s=st+ch
                    nsc=sc+logp(s[max(0,i-4):i], ch)
                    nxt.append((nsc, tuple(na), s))
        if not nxt: break
        nxt.sort(key=lambda t:-t[0])
        # dedupe by s
        seen=set(); out=[]
        for t in nxt:
            if t[2] in seen: continue
            seen.add(t[2]); out.append(t)
            if len(out)>=K: break
        states=out
    return states
if __name__=='__main__':
    fixed={0:'b',1:'y',2:'p',3:'a',4:'s'}
    st=beam_run(fixed, 4000)
    print('top beam results (bypass fixed):')
    for sc,asg,s in st[:25]:
        print(round(sc,1), s)
    st2=beam_run({}, 4000)
    print('top beam results (no prefix fixed):')
    for sc,asg,s in st2[:25]:
        print(round(sc,1), s)
