import re, json, sys, time
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_060.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
N=j['size']; rows_clue=j['rows']; cols_clue=j['columns']; quads=j['quadrants']; diags=j['diagonals']
FULL=(1<<N)-1; LEFTMASK=(1<<(N//2))-1
targets=list(quads)+list(diags); NCON=6

def gen_patterns(clue,length):
    runs=clue['runs']; total=clue['total']; m=len(runs)
    known=sum(v for v in runs if v is not None)
    nullidx=[i for i,v in enumerate(runs) if v is None]
    if not nullidx: assigns=[runs]
    else:
        S=total-known; assigns=[]
        for x in range(1,S):
            rr=list(runs); rr[nullidx[0]]=x; rr[nullidx[1]]=S-x; assigns.append(rr)
    pats=set()
    for rr in assigns:
        if sum(rr)!=total or sum(rr)+(m-1)>length: continue
        suf=[0]*(m+1)
        for i in range(m-1,-1,-1): suf[i]=suf[i+1]+rr[i]
        def rec(i,start,acc):
            if i==m: pats.add(acc); return
            rem_after=suf[i+1]+(m-1-i) if i+1<m else 0
            maxs=length-rr[i]-rem_after
            for s in range(start,maxs+1):
                rec(i+1,s+rr[i]+1,acc|(((1<<rr[i])-1)<<s))
        rec(0,0,0)
    return list(pats)

def or_and(dom):
    o=0; a=FULL
    for p in dom: o|=p; a&=p
    return o,a
def contrib(constr,r,p):
    if constr==0: return (p & LEFTMASK).bit_count() if r<N//2 else 0
    if constr==1: return (p>>(N//2)).bit_count() if r<N//2 else 0
    if constr==2: return (p & LEFTMASK).bit_count() if r>=N//2 else 0
    if constr==3: return (p>>(N//2)).bit_count() if r>=N//2 else 0
    if constr==4: return (p>>r)&1
    if constr==5: return (p>>(N-1-r))&1

def propagate(rd,cd):
    while True:
        changed=False
        rowOR=[]; rowAND=[]
        for dom in rd:
            if not dom: return False
            o,a=or_and(dom); rowOR.append(o); rowAND.append(a)
        colOR=[]; colAND=[]
        for dom in cd:
            if not dom: return False
            o,a=or_and(dom); colOR.append(o); colAND.append(a)
        # filter rows using row own forced + column forced
        for r in range(N):
            must1=rowAND[r]; must0=(~rowOR[r])&FULL
            c1=0; c0=0; bit=1<<r
            for c in range(N):
                if colAND[c]&bit: c1|=1<<c
                if not (colOR[c]&bit): c0|=1<<c
            must1|=c1; must0|=c0
            if must1&must0: return False
            dom=rd[r]
            if must1 or must0:
                new=[p for p in dom if (p&must1)==must1 and (p&must0)==0]
                if len(new)!=len(dom):
                    if not new: return False
                    rd[r]=new; changed=True
        # recompute row OR/AND after filtering
        rowOR=[]; rowAND=[]
        for dom in rd:
            o,a=or_and(dom); rowOR.append(o); rowAND.append(a)
        # filter columns
        for c in range(N):
            mu1=0; mu0=0; bit=1<<c
            for r in range(N):
                if rowAND[r]&bit: mu1|=1<<r
                if not (rowOR[r]&bit): mu0|=1<<r
            # own domain forced
            o,a=or_and(cd[c])
            must1=a|mu1; must0=((~o)&FULL)|mu0
            if must1&must0: return False
            dom=cd[c]
            if must1 or must0:
                new=[p for p in dom if (p&must1)==must1 and (p&must0)==0]
                if len(new)!=len(dom):
                    if not new: return False
                    cd[c]=new; changed=True
        # global constraints filter rows
        for constr in range(NCON):
            target=targets[constr]
            mins=[]; maxs=[]
            for r in range(N):
                vals=[contrib(constr,r,p) for p in rd[r]]
                mins.append(min(vals)); maxs.append(max(vals))
            totmin=sum(mins); totmax=sum(maxs)
            if target<totmin or target>totmax: return False
            for r in range(N):
                if mins[r]==maxs[r]: continue
                other_min=totmin-mins[r]; other_max=totmax-maxs[r]
                lo=target-other_max; hi=target-other_min
                dom=rd[r]
                new=[p for p in dom if lo<=contrib(constr,r,p)<=hi]
                if len(new)!=len(dom):
                    if not new: return False
                    rd[r]=new; changed=True
        if not changed: return True

t0=time.time()
rd=[gen_patterns(c,N) for c in rows_clue]
cd=[gen_patterns(c,N) for c in cols_clue]
print("gen time",time.time()-t0)
nodes=0; start_time=time.time()
def dfs(rd,cd,depth=0):
    global nodes
    nodes+=1
    if not propagate(rd,cd): return None
    # check solved rows
    if all(len(d)==1 for d in rd):
        # verify col domains contain row-derived pattern
        # derive col pattern from rows
        cols=[]
        for c in range(N):
            pat=0
            for r in range(N):
                if (rd[r][0]>>c)&1: pat|=1<<r
            cols.append(pat)
        for c in range(N):
            if cols[c] not in cd[c]: return None
        return rd
    # choose MRV line
    best=None
    for r,d in enumerate(rd):
        if len(d)>1 and (best is None or len(d)<best[0]): best=(len(d),'r',r)
    for c,d in enumerate(cd):
        if len(d)>1 and (best is None or len(d)<best[0]): best=(len(d),'c',c)
    if best is None: return None
    size,typ,idx=best
    if depth<8 or nodes%100==0:
        print("depth",depth,"nodes",nodes,"branch",typ,idx,"size",size,"elapsed",round(time.time()-start_time,1),flush=True)
    opts=(rd[idx] if typ=='r' else cd[idx])
    # try options; sort maybe by something? just iterate
    for p in opts:
        rd2=[list(x) for x in rd]; cd2=[list(x) for x in cd]
        if typ=='r': rd2[idx]=[p]
        else: cd2[idx]=[p]
        res=dfs(rd2,cd2,depth+1)
        if res is not None: return res
    return None

res=dfs(rd,cd)
print("done nodes",nodes,"elapsed",time.time()-start_time,"found",res is not None)
if res:
    grid=[res[r][0] for r in range(N)]
    # verify all constraints
    out=[]
    for r in range(N):
        out.append(format(grid[r], '024b')[::-1])  # bit c -> char c
    print('\n'.join(out))
    s=''.join(out)
    print("len",len(s))
    open('nonogram60_answer.txt','w').write(s)
