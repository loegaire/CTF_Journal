import math, glob
from collections import defaultdict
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
    key=(ctx,ch); v=cache.get(key)
    if v is not None: return v
    v=math.log(1e-9)
    for k in range(NG,0,-1):
        key2=ctx[-(k-1):] if k>1 else ''
        c=cnt[k].get(key2)
        if c:
            p=c.get(ch,0)/tot[k][key2]
            if p>0: v=math.log(p)+(NG-k)*(-1.5); break
    cache[key]=v; return v
AL='abcdefghijklmnopqrstuvwxyz'
def ids(seq):
    m={}; out=[]
    for c in seq:
        if c not in m: m[c]=len(m)
        out.append(m[c])
    return out
T=list('bypassexdtuveawx'); B=list('dvsxsfgexdu')
orders={'TB':T+B,'BT':B+T,'TrevB':T+B[::-1],'revTB':T[::-1]+B,'revBT':B[::-1]+T,'revTB_all':(T+B)[::-1],'revBT_all':(B+T)[::-1],
        'interleave':[x for pair in zip(T,B) for x in pair]+T[11:]}
def beam(pat, K=3000):
    NC=max(pat)+1; N=len(pat)
    states=[(0.0, ('',)*NC, '')]
    for i in range(N):
        c=pat[i]
        nxt=[]
        for sc,asg,st in states:
            a=asg[c]
            if a:
                s=st+a; nxt.append((sc+logp(s[max(0,i-4):i],a), asg, s))
            else:
                used=set(x for x in asg if x)
                for ch in AL:
                    if ch in used: continue
                    na=list(asg); na[c]=ch; s=st+ch
                    nxt.append((sc+logp(s[max(0,i-4):i],ch), tuple(na), s))
        nxt.sort(key=lambda t:-t[0])
        seen=set(); out=[]
        for t in nxt:
            if t[2] in seen: continue
            seen.add(t[2]); out.append(t)
            if len(out)>=K: break
        states=out
    return states
for name,seq in orders.items():
    pat=ids(seq)
    st=beam(pat, 2500)
    print('==',name, len(pat))
    for sc,asg,s in st[:5]:
        print('   ',round(sc,1), s)
