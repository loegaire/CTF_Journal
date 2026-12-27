import re, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from grapheme_util import graphemes
T0="999-1996-Rc1##bbcc4d1https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s₾JunePreacherVeVIIhbZWjc react🌖 Greece🐛"+"🏋️‍♂️"*3+"jasuskixd is great"
T1=T0.replace("999-1996-","14895-1996-",1)
def roman_product(text):
    runs=re.findall(r'[IVXLCDM]+', text)
    val={'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    def rv(s):
        tot=0; prev=0
        for ch in reversed(s):
            v=val[ch]
            if v<prev: tot-=v
            else: tot+=v; prev=v
        return tot
    p=1
    for r in runs: p*=rv(r)
    return p
def leap_any(text):
    for m in re.finditer(r'(?<!\w)(\d{4})(?!\w)', text):
        y=int(m.group(1))
        if (y%4==0 and y%100!=0) or y%400==0: return m.group(1)
    return None
def valid(T2):
    L=len(graphemes(T2))
    if L>131: return None
    if sum(int(c) for c in T2 if c.isdigit())!=67: return None
    if str(L) not in T2: return None
    for s in ["June","Preacher","hbZWjc","react","🌖","Greece","Rc1#","https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s","🐛","jasuskixd is great","#bbcc4d","₾"]:
        if s not in T2: return None
    if T2.count("🏋️‍♂️")<3: return None
    if roman_product(T2)!=35: return None
    lv=leap_any(T2)
    if not lv: return None
    if any(c.lower() in ('q','l') for c in T2): return None
    return lv
def digit_combos(k, target):
    if k==0:
        if target==0: yield ''
        return
    for d in range(0,10):
        if 0<=target-d<=9*(k-1):
            for rest in digit_combos(k-1,target-d): yield str(d)+rest
hits=[]
for name,S in [('T0',T0),('T1',T1)]:
    G=graphemes(S); n0=len(G)
    for r in range(1,9):
        for i in range(0,n0-r+1):
            R="".join(G[i:i+r])
            if not all(ord(c)<128 for c in R): continue
            oldsum=sum(int(c) for c in R if c.isdigit())
            for nn in range(1, r+1):  # n<=r so len<=131
                L=n0-r+nn
                if L>131: continue
                sL=str(L)
                # N built from digits and '-', must contain sL somewhere in T2
                # enumerate all strings of len nn over {0..9,-} with digit sum oldsum, containing sL in T2 (allow boundary overlap)
                free=nn
                # simple: require sL inside N for now, plus allow boundary overlap cases via q
                for q in range(max(0,i-2), i+nn):
                    ok=True; forced={}
                    for k,ch in enumerate(sL):
                        pos=q+k
                        if pos < i:
                            if G[pos]!=ch: ok=False; break
                        elif pos < i+nn:
                            forced[pos-i]=ch
                        else:
                            orig=pos-nn+r
                            if orig>=n0 or G[orig]!=ch: ok=False; break
                    if not ok: continue
                    free_pos=[k for k in range(nn) if k not in forced]
                    if len(free_pos)>5: continue
                    for mask in range(1<<len(free_pos)):
                        vals={}; rest=[]
                        for idx,k in enumerate(free_pos):
                            if mask>>idx & 1: vals[k]='-'
                            else: rest.append(k)
                        need=oldsum-sum(int(v) for v in forced.values() if v.isdigit())
                        if need<0 or need>9*len(rest): continue
                        for digs in digit_combos(len(rest), need):
                            N=[None]*nn
                            for k,v in forced.items(): N[k]=v
                            for k,v in vals.items(): N[k]=v
                            for k,d in zip(rest,digs): N[k]=d
                            Ns=''.join(N)
                            T2="".join(G[:i])+Ns+"".join(G[i+r:])
                            lv=valid(T2)
                            if lv:
                                hits.append((name,i,R,Ns,L,lv))
                                print("HIT", name, "R",repr(R),"->",repr(Ns),"L",L,"leap",lv)
print("TOTAL", len(hits))
