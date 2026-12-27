import re, sys, itertools
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from grapheme_util import graphemes

T="14895-1996-Rc1##bbcc4d1https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s₾JunePreacherVeVIIhbZWjc react🌖 Greece🐛"+"🏋️‍♂️"*3+"jasuskixd is great"
G=graphemes(T); n=len(G)
print("start graphemes", n, "cp", len(T), "u16", sum(2 if ord(c)>0xFFFF else 1 for c in T))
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
    if len(graphemes(T2))!=TARGET_LEN[0]: return False
    if sum(int(c) for c in T2 if c.isdigit())!=67: return False
    if str(TARGET_LEN[0]) not in T2: return False
    for s in ["June","Preacher","hbZWjc","react","🌖","Greece","Rc1#","https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s","🐛","jasuskixd is great","#bbcc4d","₾"]:
        if s not in T2: return False
    if T2.count("🏋️‍♂️")<3: return False
    if roman_product(T2)!=35: return False
    if not leap_ok(T2): return False
    if any(c.lower() in ('q','l') for c in T2): return False
    return True
TARGET_LEN=[n]
def digit_combos(k, target):
    if k==0:
        if target==0: yield ''
        return
    for d in range(0,10):
        if 0<=target-d<=9*(k-1):
            for rest in digit_combos(k-1,target-d): yield str(d)+rest
hits=[]
def try_N(i, R, N):
    T2="".join(G[:i])+N+"".join(G[i+len(R):])
    if valid(T2):
        hits.append((i,R,N,T2))
        print("HIT:", i, repr(R), "->", repr(N), "len", TARGET_LEN[0])
for r in range(1,9):
    for i in range(0,n-r+1):
        R="".join(G[i:i+r])
        if not all(ord(c)<128 for c in R): continue
        oldsum=sum(int(c) for c in R if c.isdigit())
        for nn in range(1,9):
            L=n-r+nn
            if L>131 or L<20: continue
            TARGET_LEN[0]=L
            sL=str(L)
            # Case 1: N contains sL; optional leap from LEAPS; other chars digits or '-'
            # generate templates: choose position for sL and leap (or none)
            # build via recursive placement slots
            # We'll enumerate: place sL at position p1; optionally place leap at p2 (non-overlapping); require boundary dashes around leap as needed
            # Simpler: generate candidate N with sL at every position; then filter/construct.
            # Represent N as list of chars; fill sL; fill leap; separators; digits for rest with sum.
            for p1 in range(0, nn-len(sL)+1):
                base1=[None]*nn
                for k,ch in enumerate(sL): base1[p1+k]=ch
                # option no leap (only valid if existing 1996 intact - we'll still let validator decide)
                rem_positions=[k for k in range(nn) if base1[k] is None]
                # fill all remaining with digits or '-' : try digit fillers only and digit+'-'
                if not any(k in (3,4,5,6,7,8) for k in range(i,i+r)):
                    # existing 1996 untouched (roughly); fill with digits
                    need=oldsum-sum(int(c) for c in sL)
                    for digs in digit_combos(len(rem_positions), need):
                        N=list(base1)
                        for k,d in zip(rem_positions, digs): N[k]=d
                        try_N(i, R, ''.join(N))
                # option with leap placed
                for lv in LEAPS:
                    for p2 in range(0, nn-len(lv)+1):
                        # check overlap
                        if any(base1[p2+k] is not None for k in range(len(lv))): continue
                        N0=base1[:]
                        for k,ch in enumerate(lv): N0[p2+k]=ch
                        rem=[k for k in range(nn) if N0[k] is None]
                        # boundary chars around leap: positions p2-1 (or external) and p2+len(lv) (or external)
                        left_idx=p2-1; right_idx=p2+len(lv)
                        # choose separators where needed
                        # try filling rem with digits or '-' at boundary positions
                        # enumerate choices: boundary positions must be '-' if internal and neighbor is word
                        opts=[]
                        for k in rem:
                            opts.append(['-'] if k in (left_idx, right_idx) else list('0123456789'))
                        # We'll iterate only over choices for boundary positions, then digits
                        # enforce: if left_idx>=0 and external char is word -> must '-'; similarly right
                        ext_left = ''.join(G[max(0,i-1):i])[-1:] if i>0 else ''
                        ext_right = ''.join(G[i+r:i+r+1]) if i+r<n else ''
                        def isword(ch): return ch.isalnum() or ch=='_'
                        need_left = (left_idx<0 and isword(ext_left)) or (left_idx>=0)
                        need_right = (right_idx>=nn and isword(ext_right)) or (right_idx<nn)
                        if left_idx>=0:
                            N0[left_idx]='-'
                        if right_idx<nn:
                            N0[right_idx]='-'
                        rem2=[k for k in range(nn) if N0[k] is None]
                        # digits remaining: sum needed
                        need=oldsum-sum(int(c) for c in N0 if c is not None and c.isdigit())
                        for digs in digit_combos(len(rem2), need):
                            N=list(N0)
                            for k,d in zip(rem2, digs): N[k]=d
                            try_N(i, R, ''.join(N))
print("total hits:", len(hits))
for h in hits[:20]:
    print("R",repr(h[1]),"->",repr(h[2]))
