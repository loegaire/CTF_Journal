import re, sys, itertools
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from grapheme_util import graphemes
T1="14895-1996-Rc1##bbcc4d1https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s₾JunePreacherVeVIIhbZWjc react🌖 Greece🐛"+"🏋️‍♂️"*3+"jasuskixd is great"
G=graphemes(T1); n0=len(G)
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
def leap_ok(text):
    for m in re.finditer(r'(?<!\w)((?:19|20)\d{2})(?!\w)', text):
        y=int(m.group(1))
        if (y%4==0 and y%100!=0) or y%400==0: return True
    return False
def valid(T2):
    L=len(graphemes(T2))
    if L>131: return False
    if sum(int(c) for c in T2 if c.isdigit())!=67: return False
    if str(L) not in T2: return False
    for s in ["June","Preacher","hbZWjc","react","🌖","Greece","Rc1#","https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s","🐛","jasuskixd is great","#bbcc4d","₾"]:
        if s not in T2: return False
    if T2.count("🏋️‍♂️")<3: return False
    if roman_product(T2)!=35: return False
    if not leap_ok(T2): return False
    if any(c.lower() in ('q','l') for c in T2): return False
    return True
def digit_combos(k, target):
    if k==0:
        if target==0: yield ''
        return
    for d in range(0,10):
        if 0<=target-d<=9*(k-1):
            for rest in digit_combos(k-1,target-d): yield str(d)+rest
hits=[]
# For each R, n<=r; L = 131-r+n; sL=str(L); occurrence can start in T2 at absolute q, overlapping N
for r in range(1,9):
    for i in range(0,n0-r+1):
        R="".join(G[i:i+r])
        if not all(ord(c)<128 for c in R): continue
        oldsum=sum(int(c) for c in R if c.isdigit())
        for nn in range(1,r+1):
            L=n0-r+nn
            if L>131: continue
            sL=str(L)
            # T2 = G[:i] + N + G[i+r:]; len(T2)=n0-r+nn
            # try q from i-2 to i+nn-1
            for q in range(max(0,i-2), i+nn):
                # check parts of sL outside N match T1
                ok=True; forced={}
                for k,ch in enumerate(sL):
                    pos=q+k
                    if pos < i:
                        # must match original text at pos
                        if G[pos]!=ch: ok=False; break
                    elif pos < i+nn:
                        forced[pos-i]=ch
                    else:
                        orig=pos-nn+r  # index in G
                        if orig>=n0 or G[orig]!=ch: ok=False; break
                if not ok: continue
                free=[k for k in range(nn) if k not in forced]
                if len(free)>5: continue
                for mask in range(1<<len(free)):
                    vals={}; rest=[]
                    for idx,k in enumerate(free):
                        if mask>>idx & 1: vals[k]='-'
                        else: rest.append(k)
                    need=oldsum-sum(int(v) for v in forced.values() if v.isdigit())-sum(int(vals[k]) for k in vals if vals[k]!='-')
                    if need<0 or need>9*len(rest): continue
                    for digs in digit_combos(len(rest), need):
                        N=[None]*nn
                        for k,v in forced.items(): N[k]=v
                        for k,v in vals.items(): N[k]=v
                        for k,d in zip(rest,digs): N[k]=d
                        Ns=''.join(N)
                        T2="".join(G[:i])+Ns+"".join(G[i+r:])
                        if valid(T2):
                            hits.append((i,R,Ns,L,T2))
                            print("HIT:", i, repr(R), "->", repr(Ns), "L", L)
print("TOTAL", len(hits))
