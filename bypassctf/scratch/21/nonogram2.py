import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq43_vault_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq43_aliases_answer.txt').read().strip()
blocks=chain.get_seq(44,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
nm=json.loads(fd['damaged-clues.json'])
N=nm['size']; rows=nm['rows']; cols=nm['columns']; quads=nm['quadrants']; diags=nm['diagonals']
FULL=(1<<N)-1
def comps_pos(R,m):
    if m==0: yield []; return
    if m==1:
        if R>=1: yield [R]
        return
    for first in range(1,R-m+2):
        for rest in comps_pos(R-first,m-1): yield [first]+rest
def gap_vectors(Z,k):
    if k==1:
        for g0 in range(Z+1): yield [g0,Z-g0]
        return
    def inner(idx,rem):
        if idx==k-2:
            if rem>=1: yield [rem]
            return
        for g in range(1,rem-(k-2-idx)+1):
            for rest in inner(idx+1,rem-g): yield [g]+rest
    for s in range(k-1,Z+1):
        for inn in inner(0,s):
            rem=Z-s
            for g0 in range(rem+1): yield [g0]+inn+[rem-g0]
def gen_patterns(clue):
    runs=clue['runs']; total=clue['total']
    missing=[i for i,x in enumerate(runs) if x is None]
    known_sum=sum(x for x in runs if x is not None)
    R=total-known_sum; pats=set()
    for assignment in comps_pos(R,len(missing)):
        full=list(runs)
        for idx,val in zip(missing,assignment): full[idx]=val
        k=len(full); Z=N-total
        if Z<k-1: continue
        for gaps in gap_vectors(Z,k):
            bits=0; pos=gaps[0]
            for i,r in enumerate(full):
                bits |= ((1<<r)-1)<<pos
                pos+=r
                if i<k-1: pos+=gaps[i+1]
            pats.add(bits)
    return list(pats)
rowpats0=[gen_patterns(c) for c in rows]
colpats0=[gen_patterns(c) for c in cols]
quads_cells=[(0,0,12,12),(0,12,12,24),(12,0,24,12),(12,12,24,24)]
diag_cells=[ [(i,i) for i in range(N)], [(i,N-1-i) for i in range(N)] ]
def propagate(row1,row0,col1,col0,rowcands,colcands):
    row1=row1[:]; row0=row0[:]; col1=col1[:]; col0=col0[:]
    rowcands=[list(c) for c in rowcands]; colcands=[list(c) for c in colcands]
    changed=True
    while changed:
        changed=False
        for i in range(N):
            cands=rowcands[i]
            r0=row0[i]; r1=row1[i]
            filt=[p for p in cands if (p & r0)==0 and (p & r1)==r1]
            if not filt: return None
            rowcands[i]=filt
            andm=FULL; orm=0
            for p in filt: andm&=p; orm|=p
            f1=andm & ~r1
            f0=(FULL^orm) & ~r0
            if f1 or f0:
                changed=True
                for j in range(N):
                    if f1>>j&1:
                        row1[i]|=1<<j; col1[j]|=1<<i
                    elif f0>>j&1:
                        row0[i]|=1<<j; col0[j]|=1<<i
        for j in range(N):
            cands=colcands[j]
            c0=col0[j]; c1=col1[j]
            filt=[p for p in cands if (p & c0)==0 and (p & c1)==c1]
            if not filt: return None
            colcands[j]=filt
            andm=FULL; orm=0
            for p in filt: andm&=p; orm|=p
            f1=andm & ~c1
            f0=(FULL^orm) & ~c0
            if f1 or f0:
                changed=True
                for i in range(N):
                    if f1>>i&1:
                        col1[j]|=1<<i; row1[i]|=1<<j
                    elif f0>>i&1:
                        col0[j]|=1<<i; row0[i]|=1<<j
        # sanity: no cell both 0 and 1
        for i in range(N):
            if row1[i]&row0[i]: return None
        # quadrants
        for qi,(r0_,c0_,r1_,c1_) in enumerate(quads_cells):
            target=quads[qi]
            ones=0; unk=0
            for i in range(r0_,r1_):
                for j in range(c0_,c1_):
                    b=1<<j
                    if row1[i]&b: ones+=1
                    elif not (row0[i]&b): unk+=1
            if ones>target or ones+unk<target: return None
            if ones==target and unk>0:
                changed=True
                for i in range(r0_,r1_):
                    for j in range(c0_,c1_):
                        b=1<<j
                        if not (row1[i]&b) and not (row0[i]&b):
                            row0[i]|=b; col0[j]|=1<<i
            elif ones+unk==target and unk>0:
                changed=True
                for i in range(r0_,r1_):
                    for j in range(c0_,c1_):
                        b=1<<j
                        if not (row1[i]&b) and not (row0[i]&b):
                            row1[i]|=b; col1[j]|=1<<i
            if row1[i]&row0[i]: return None
        # diagonals
        for di,dc in enumerate(diag_cells):
            target=diags[di]
            ones=0; unk=0
            for (i,j) in dc:
                b=1<<j
                if row1[i]&b: ones+=1
                elif not (row0[i]&b): unk+=1
            if ones>target or ones+unk<target: return None
            if ones==target and unk>0:
                changed=True
                for (i,j) in dc:
                    b=1<<j
                    if not (row1[i]&b) and not (row0[i]&b):
                        row0[i]|=b; col0[j]|=1<<i
            elif ones+unk==target and unk>0:
                changed=True
                for (i,j) in dc:
                    b=1<<j
                    if not (row1[i]&b) and not (row0[i]&b):
                        row1[i]|=b; col1[j]|=1<<i
        for i in range(N):
            if row1[i]&row0[i]: return None
    return row1,row0,col1,col0,rowcands,colcands
row1=[0]*N; row0=[0]*N; col1=[0]*N; col0=[0]*N
state=propagate(row1,row0,col1,col0,rowpats0,colpats0)
print("initial:", "FAIL" if state is None else "ok")
if state:
    r1,r0,c1,c0,rc,cc=state
    print("unknown after initial:",sum(1 for i in range(N) for j in range(N) if not (r1[i]>>j&1) and not (r0[i]>>j&1)))

import time
nodes=[0]
T0=time.time()
def choose_branch(r1,r0,c1,c0,rc,cc):
    # find line with smallest candidate count among lines having unknown cells
    best=None
    for i in range(N):
        unk=FULL & ~(r1[i]|r0[i])
        if unk:
            L=len(rc[i])
            if best is None or L<best[0]: best=(L,'row',i,unk)
    for j in range(N):
        unk=FULL & ~(c1[j]|c0[j])
        if unk:
            L=len(cc[j])
            if best is None or L<best[0]: best=(L,'col',j,unk)
    if best is None: return None
    L,typ,idx,unk=best
    cands=rc[idx] if typ=='row' else cc[idx]
    # choose unknown cell with most balanced split
    bestpos=None
    for pos in range(N):
        if unk>>pos&1:
            ones=sum(1 for p in cands if (p>>pos)&1)
            balance=abs(ones*2-L)
            if bestpos is None or balance<bestpos[0]: bestpos=(balance,pos,ones)
    return bestpos,typ,idx
def dfs(r1,r0,c1,c0,rc,cc):
    nodes[0]+=1
    if nodes[0]%50==0: print("nodes",nodes[0],"time",round(time.time()-T0,1),flush=True)
    st=propagate(r1,r0,c1,c0,rc,cc)
    if st is None: return None
    r1,r0,c1,c0,rc,cc=st
    if all((r1[i]|r0[i])==FULL for i in range(N)): return (r1,r0)
    br=choose_branch(r1,r0,c1,c0,rc,cc)
    if br is None: return None
    (balance,pos,ones),typ,idx=br
    tried_first=1 if ones*2>=len(rc[idx] if typ=='row' else cc[idx]) else 0
    for val in (tried_first,1-tried_first):
        nr1=r1[:]; nr0=r0[:]; nc1=c1[:]; nc0=c0[:]
        if typ=='row': nr1[idx]|=1<<pos; nc1[pos]|=1<<idx
        else: nc1[idx]|=1<<pos; nr1[pos]|=1<<idx
        res=dfs(nr1,nr0,nc1,nc0,rc,cc)
        if res is not None: return res
    return None
res=dfs(row1,row0,col1,col0,rowpats0,colpats0)
print("nodes",nodes[0],"found:",res is not None,"time",round(time.time()-T0,1))
if res:
    r1,r0=res
    board=[[1 if (r1[i]>>j)&1 else 0 for j in range(N)] for i in range(N)]
    s="".join(str(board[i][j]) for i in range(N) for j in range(N))
    print("board len",len(s))
    # verify quadrant and diagonal counts
    print("quad counts:",[sum(board[i][j] for i in range(r0_,r1_) for j in range(c0_,c1_)) for (r0_,c0_,r1_,c1_) in quads_cells],"want",quads)
    print("diag counts:",[sum(board[i][i] for i in range(N)),sum(board[i][N-1-i] for i in range(N))],"want",diags)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq44_mosaic_answer.txt','w').write(s)
    print("saved")
