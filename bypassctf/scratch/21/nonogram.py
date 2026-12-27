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
    R=total-known_sum; pats=[]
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
            pats.append(bits)
    return list(set(pats))
rowpats0=[gen_patterns(c) for c in rows]
colpats0=[gen_patterns(c) for c in cols]
# verify totals
print("generated",sum(map(len,rowpats0)),sum(map(len,colpats0)))
# cells: list of N lists of 0/-1
cells=[[-1]*N for _ in range(N)]
quads_cells=[[(r,c) for r in range(12) for c in range(12)],[(r,c) for r in range(12) for c in range(12,N)],[(r,c) for r in range(12,N) for c in range(12)],[(r,c) for r in range(12,N) for c in range(12,N)]]
diag_cells=[[(i,i) for i in range(N)],[(i,N-1-i) for i in range(N)]]
def propagate(cells, rowcands, colcands):
    rowcands=[list(c) for c in rowcands]; colcands=[list(c) for c in colcands]
    changed=True
    while changed:
        changed=False
        # rows
        for i in range(N):
            c=cells[i]
            pats=rowcands[i]
            filt=[p for p in pats if all((((p>>j)&1)==c[j]) for j in range(N) if c[j]!=-1)]
            if not filt: return None
            rowcands[i]=filt
            andm=FULL
            orm=0
            for p in filt: andm&=p; orm|=p
            f1=andm; f0=FULL^orm
            for j in range(N):
                if f1>>j&1 and c[j]==-1: c[j]=1; changed=True
                elif f0>>j&1 and c[j]==-1: c[j]=0; changed=True
        # columns
        for j in range(N):
            pats=colcands[j]
            colv=[cells[i][j] for i in range(N)]
            filt=[p for p in pats if all((((p>>i)&1)==colv[i]) for i in range(N) if colv[i]!=-1)]
            if not filt: return None
            colcands[j]=filt
            andm=FULL; orm=0
            for p in filt: andm&=p; orm|=p
            f1=andm; f0=FULL^orm
            for i in range(N):
                if f1>>i&1 and cells[i][j]==-1: cells[i][j]=1; changed=True
                elif f0>>i&1 and cells[i][j]==-1: cells[i][j]=0; changed=True
        # quadrants
        for qi,qc in enumerate(quads_cells):
            target=quads[qi]
            ones=sum(1 for (r,c) in qc if cells[r][c]==1)
            unk=[(r,c) for (r,c) in qc if cells[r][c]==-1]
            if ones>target or ones+len(unk)<target: return None
            if ones==target:
                for (r,c) in unk: cells[r][c]=0; changed=True
            elif ones+len(unk)==target:
                for (r,c) in unk: cells[r][c]=1; changed=True
        # diagonals
        for di,dc in enumerate(diag_cells):
            target=diags[di]
            ones=sum(1 for (r,c) in dc if cells[r][c]==1)
            unk=[(r,c) for (r,c) in dc if cells[r][c]==-1]
            if ones>target or ones+len(unk)<target: return None
            if ones==target:
                for (r,c) in unk: cells[r][c]=0; changed=True
            elif ones+len(unk)==target:
                for (r,c) in unk: cells[r][c]=1; changed=True
    return (cells, rowcands, colcands)
state=propagate(cells,rowpats0,colpats0)
print("initial propagation:", "FAIL" if state is None else "ok")
if state:
    cells,rowcands,colcands=state
    unknown=sum(1 for i in range(N) for j in range(N) if cells[i][j]==-1)
    print("unknown cells after propagation:",unknown)
    print("min rowcand",min(map(len,rowcands)),"min colcand",min(map(len,colcands)))
