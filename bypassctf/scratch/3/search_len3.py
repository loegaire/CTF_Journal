import re, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from grapheme_util import graphemes
T0="999-1996-Rc1##bbcc4d1https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s₾JunePreacherVeVIIhbZWjc react🌖 Greece🐛"+"🏋️‍♂️"*3+"jasuskixd is great"
G=graphemes(T0); n0=len(G)
LEAPS=[str(y) for y in range(1904,2100,4) if not (y%100==0 and y%400!=0)]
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
def gen_N(nn, sL, leap, oldsum):
    results=set()
    blocks=[sL]+([leap] if leap else [])
    total=sum(len(x) for x in blocks)
    if total>nn: return results
    # choose positions for blocks among nn, non-overlapping; fill rest with digits or '-'
    import itertools
    idxs=list(range(nn))
    def place(blocks, used):
        if not blocks:
            yield [None]*nn
            return
    # brute force: choose start positions for each block
    def rec(bi, occ):
        if bi==len(blocks):
            yield list(occ)
            return
        bl=blocks[bi]
        for p in range(0, nn-len(bl)+1):
            if any(occ[p+k] is not None for k in range(len(bl))): continue
            occ2=occ[:]
            for k,ch in enumerate(bl): occ2[p+k]=ch
            yield from rec(bi+1, occ2)
    for occ in rec(0, [None]*nn):
        rem=[k for k in range(nn) if occ[k] is None]
        # iterate masks for '-' vs digit
        for mask in range(1<<len(rem)):
            b=occ[:]; rest=[]
            for idx,k in enumerate(rem):
                if mask>>idx & 1: b[k]='-'
                else: rest.append(k)
            need=oldsum-sum(int(c) for c in b if c is not None and c.isdigit())
            if need<0 or need>9*len(rest): continue
            for digs in digit_combos(len(rest), need):
                N=b[:]
                for k,d in zip(rest,digs): N[k]=d
                results.add(''.join(N))
    return results
hits=[]
for r in range(1,9):
    for i in range(0,n0-r+1):
        R="".join(G[i:i+r])
        if not all(ord(c)<128 for c in R): continue
        oldsum=sum(int(c) for c in R if c.isdigit())
        for delta in (-2,-1,0,1,2):
            nn=r+delta
            if nn<1 or nn>8: continue
            L=n0-r+nn
            if L>131 or L<100: continue
            sL=str(L)
            for leap in [None]+LEAPS:
                for N in gen_N(nn, sL, leap, oldsum):
                    T2="".join(G[:i])+N+"".join(G[i+r:])
                    if valid(T2):
                        hits.append((i,R,N,L,T2))
                        print("HIT:", i, repr(R), "->", repr(N), "L", L)
                        if len(hits)>50: sys.exit(0)
print("TOTAL", len(hits))
