import os, sys, time
sys.path.insert(0,'scratch/54/page4')
from analyze import tiles, orient, is_dark, dist, TH
tids=sorted(tiles.keys()); ti={t:i for i,t in enumerate(tids)}
keys=[(t,k) for t in tids for k in range(4)]  # index = 4*ti+k
IDX={a:i for i,a in enumerate(keys)}
def bit(a): return 1<<IDX[a]
ALL=(1<<len(keys))-1
# compat masks
Rmask=[0]*len(keys); Dmask=[0]*len(keys)
predR=[0]*len(keys); predD=[0]*len(keys)
for ia,a in enumerate(keys):
    ea=orient[a]
    for ib,b in enumerate(keys):
        if b[0]==a[0]: continue
        eb=orient[b]
        if not is_dark(ea[1]) and not is_dark(eb[3]) and dist(ea[1],eb[3])<=TH:
            Rmask[ia]|=1<<ib; predR[ib]|=1<<ia
        if not is_dark(ea[2]) and not is_dark(eb[0]) and dist(ea[2],eb[0])<=TH:
            Dmask[ia]|=1<<ib; predD[ib]|=1<<ia

N=7; NC=N*N
def cell_domain(r,c):
    m=0
    for ia,a in enumerate(keys):
        es=orient[a]; ok=True
        for s in range(4):
            exterior=(s==0 and r==0) or (s==1 and c==N-1) or (s==2 and r==N-1) or (s==3 and c==0)
            if exterior != is_dark(es[s]): ok=False;break
        if ok: m|=1<<ia
    return m
base_dom=[cell_domain(r,c) for r in range(N) for c in range(N)]
# anchor (0,0) = LV93HWJS k=0
anc_bit=bit(('LV93HWJS',0))
base_dom[0]=anc_bit
# remove anchor tile from others
anc_tile_mask=0xF<<(4*ti['LV93HWJS'])
for i in range(1,NC): base_dom[i]&=~anc_tile_mask
print("initial domain popcounts:", [bin(m).count('1') for m in base_dom])
print("sum",sum(bin(m).count('1') for m in base_dom))

def union_over(mask, table):
    u=0
    while mask:
        lsb=mask & -mask
        u|=table[lsb.bit_length()-1]
        mask^=lsb
    return u

def arc_consistency(dom):
    changed=True
    while changed:
        changed=False
        for r in range(N):
            for c in range(N):
                A=r*N+c
                if c+1<N:
                    B=A+1
                    aL=union_over(dom[B],predR); aR=union_over(dom[A],Rmask)
                    nA=dom[A]&aL; nB=dom[B]&aR
                    if nA!=dom[A] or nB!=dom[B]:
                        if not nA or not nB: return False
                        dom[A]=nA; dom[B]=nB; changed=True
                if r+1<N:
                    B=A+N
                    aT=union_over(dom[B],predD); aB=union_over(dom[A],Dmask)
                    nT=dom[A]&aT; nB=dom[B]&aB
                    if nT!=dom[A] or nB!=dom[B]:
                        if not nT or not nB: return False
                        dom[A]=nT; dom[B]=nB; changed=True
    return True

def uniqueness(dom):
    changed=True
    while changed:
        changed=False
        for A in range(NC):
            d=dom[A]
            if d and (d & (d-1))==0:  # singleton
                ib=d.bit_length()-1; t=ib>>2
                tm=0xF<<(4*t)
                for B in range(NC):
                    if B!=A and (dom[B]&tm):
                        nd=dom[B]&~tm
                        if not nd: return False
                        dom[B]=nd; changed=True
    return True

def propagate(dom):
    while True:
        if not arc_consistency(dom): return False
        before=dom[:]
        if not uniqueness(dom): return False
        if dom==before: return True

nodes=0; solutions=[]; start=time.time()
def search(dom):
    global nodes
    nodes+=1
    if nodes%500==0:
        print("nodes",nodes,"elapsed",round(time.time()-start,1), "assigned", sum(1 for d in dom if d and (d&(d-1))==0), file=sys.stderr)
    # find unassigned cell: domain not singleton
    best=None; bestn=10**9
    for A,d in enumerate(dom):
        n=bin(d).count('1')
        if n>1 and n<bestn:
            bestn=n; best=A
            if n==2: break
    if best is None:
        solutions.append(dom[:]); print("SOLUTION",len(solutions),"nodes",nodes,file=sys.stderr); return True
    d=dom[best]
    # order candidates
    cands=[]
    m=d
    while m:
        lsb=m&-m; cands.append(lsb); m^=lsb
    for b in cands:
        nd=dom[:]; nd[best]=b
        if propagate(nd):
            if search(nd): return True
    return False

d0=base_dom[:]
ok=propagate(d0)
print("initial propagate ok",ok)
if ok: search(d0)
print("nodes",nodes,"solutions",len(solutions),"time",round(time.time()-start,2))
if solutions:
    sol=solutions[0]
    ans=[]
    for A in range(NC):
        ib=sol[A].bit_length()-1; t,k=keys[ib]
        ans.append(f"{t}:{k}")
    s=",".join(ans)
    print("ANSWER:",s)
    open('scratch/54/page4_answer.txt','w').write(s)
