import re, json, sys, time
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_035.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
N=j['size']; rows_clue=j['rows']; cols_clue=j['columns']; quads=j['quadrants']; diags=j['diagonals']
FULL=(1<<N)-1

def gen_patterns(clue,length):
    runs=clue['runs']; total=clue['total']; m=len(runs)
    known=sum(v for v in runs if v is not None)
    nullidx=[i for i,v in enumerate(runs) if v is None]
    assigns=[]
    if not nullidx:
        assigns=[runs]
    elif len(nullidx)==2:
        S=total-known
        for x in range(1,S):
            rr=list(runs); rr[nullidx[0]]=x; rr[nullidx[1]]=S-x
            assigns.append(rr)
    else:
        raise ValueError
    pats=set()
    for rr in assigns:
        if sum(rr)!=total: continue
        if sum(rr)+(m-1)>length: continue
        # suffix sums for placement
        suf=[0]*(m+1)
        for i in range(m-1,-1,-1): suf[i]=suf[i+1]+rr[i]
        def rec(i,start,acc):
            if i==m:
                pats.add(acc); return
            rem_after=suf[i+1]+(m-1-i) if i+1<m else 0
            maxs=length-rr[i]-rem_after
            for s in range(start,maxs+1):
                rec(i+1, s+rr[i]+1, acc | (((1<<rr[i])-1)<<s))
        rec(0,0,0)
    return list(pats)

print("generating row patterns...")
rd=[gen_patterns(c,N) for c in rows_clue]
print("generating col patterns...")
cd=[gen_patterns(c,N) for c in cols_clue]
print("initial row sizes",[len(x) for x in rd])
print("initial col sizes",[len(x) for x in cd])

def filter_by_masks(dom,must1,must0):
    # keep p with (p&must1)==must1 and (p&must0)==0
    if not must1 and not must0: return dom,False
    out=[]
    for p in dom:
        if (p & must1)==must1 and (p & must0)==0: out.append(p)
    return out, len(out)!=len(dom)

def or_and(dom):
    o=0; a=FULL
    for p in dom:
        o|=p; a&=p
    return o,a

# global constraints definitions: list of (target, list of (row_index, contribution function attr))
# We'll compute per-row contributions per constraint using helper arrays precomputed per pattern? dynamic.
# Constraint attrs: for row r, contribution of pattern p:
# TL: if r<12: popcount(p & 0xFFF) else 0
# TR: if r<12: popcount(p >> 12) else 0
# BL: if r>=12: popcount(p & 0xFFF) else 0
# BR: if r>=12: popcount(p >> 12) else 0
# DM: (p >> r)&1
# DA: (p >> (N-1-r))&1
LEFTMASK=(1<<(N//2))-1
def contrib(constr,r,p):
    if constr==0: return (p & LEFTMASK).bit_count() if r<N//2 else 0
    if constr==1: return (p>>(N//2)).bit_count() if r<N//2 else 0
    if constr==2: return (p & LEFTMASK).bit_count() if r>=N//2 else 0
    if constr==3: return (p>>(N//2)).bit_count() if r>=N//2 else 0
    if constr==4: return (p>>r)&1
    if constr==5: return (p>>(N-1-r))&1
targets=list(quads)+list(diags)
NCON=6

def propagate(rd,cd,verbose=False):
    rounds=0
    while True:
        rounds+=1
        changed=False
        # compute row OR/AND
        rowOR=[]; rowAND=[]
        for dom in rd:
            if not dom: return False,rd,cd
            o,a=or_and(dom); rowOR.append(o); rowAND.append(a)
        # column OR/AND
        colOR=[]; colAND=[]
        for dom in cd:
            if not dom: return False,rd,cd
            o,a=or_and(dom); colOR.append(o); colAND.append(a)
        # derive forced masks for rows from row domains and column domains
        for r in range(N):
            must1=rowAND[r]
            must0=(~rowOR[r])&FULL
            # from columns: for each c, bit r of colAND/colOR
            c1=0; c0=0
            for c in range(N):
                bit=1<<r
                if colAND[c] & bit: c1 |= 1<<c
                if not (colOR[c] & bit): c0 |= 1<<c
            must1 |= c1; must0 |= c0
            if must1 & must0:
                if verbose: print("contradiction row",r,"must1",bin(must1),"must0",bin(must0))
                return False,rd,cd
            newdom,ch=filter_by_masks(rd[r],must1,must0)
            if ch:
                if not newdom: return False,rd,cd
                rd[r]=newdom; changed=True
        # after row filtering, derive forced masks for columns from row domains and col domains
        # recompute row OR/AND
        rowOR=[]; rowAND=[]
        for dom in rd:
            o,a=or_and(dom); rowOR.append(o); rowAND.append(a)
        for c in range(N):
            must1=colAND[c] if False else 0
            # compute from current row domains
            mu1=0; mu0=0
            for r in range(N):
                bit=1<<c
                if rowAND[r] & bit: mu1 |= 1<<r
                if not (rowOR[r] & bit): mu0 |= 1<<r
            # also col own domain forced
            # recompute col OR/AND? we have old colOR/c; but after row filtering, col domain unchanged yet; use old colAND/colOR plus row forced
            o=0; a=FULL
            for p in cd[c]: o|=p; a&=p
            must1 = a | mu1
            must0 = ((~o)&FULL) | mu0
            if must1 & must0:
                if verbose: print("contradiction col",c)
                return False,rd,cd
            newdom,ch=filter_by_masks(cd[c],must1,must0)
            if ch:
                if not newdom: return False,rd,cd
                cd[c]=newdom; changed=True
        # global constraints filtering on row domains
        for constr in range(NCON):
            target=targets[constr]
            mins=[]; maxs=[]
            for r in range(N):
                vals=[contrib(constr,r,p) for p in rd[r]]
                mins.append(min(vals)); maxs.append(max(vals))
            totmin=sum(mins); totmax=sum(maxs)
            if target<totmin or target>totmax:
                if verbose: print("global contradiction constr",constr,"target",target,"range",totmin,totmax)
                return False,rd,cd
            for r in range(N):
                if mins[r]==maxs[r]: continue
                other_min=totmin-mins[r]; other_max=totmax-maxs[r]
                lo=target-other_max; hi=target-other_min
                newdom=[p for p in rd[r] if lo<=contrib(constr,r,p)<=hi]
                if len(newdom)!=len(rd[r]):
                    if not newdom: return False,rd,cd
                    rd[r]=newdom; changed=True
        if verbose: print("round",rounds,"sizes row",[len(x) for x in rd],"col",[len(x) for x in cd])
        if not changed:
            return True,rd,cd

ok,rd,cd=propagate(rd,cd,verbose=True)
print("propagate ok",ok,"row sizes",[len(x) for x in rd],"col sizes",[len(x) for x in cd])
# check if solved
if ok and all(len(x)==1 for x in rd):
    print("SOLVED BY PROPAGATION")
    grid=[rd[r][0] for r in range(N)]
    print("row patterns",[hex(p) for p in grid])
