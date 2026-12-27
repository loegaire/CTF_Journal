import sys,json,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

N=24; FULL=(1<<N)-1
PC=[bin(x).count('1') for x in range(1<<N)]

def patterns(line):
    runs=line['runs']; total=line['total']; k=len(runs)
    nones=[i for i,x in enumerate(runs) if x is None]
    nk=sum(x for x in runs if x is not None); rem=total-nk
    res=set()
    if len(nones)==0: assigns=[()]
    elif len(nones)==2: assigns=[(a,rem-a) for a in range(1,rem)]
    else: raise ValueError
    for asg in assigns:
        rr=[]; j=0
        for x in runs:
            if x is None: rr.append(asg[j]); j+=1
            else: rr.append(x)
        if any(x<=0 for x in rr): continue
        s=sum(rr)+(k-1)
        if s>N: continue
        extra=N-s
        def rec(idx,left,gaps):
            if idx==k:
                gaps2=gaps+[left]
                pos=0; mask=0
                for gi,gv in enumerate(gaps2):
                    pos+=gv
                    if 0<gi<k: pos+=1
                    if gi<k:
                        mask|=((1<<rr[gi])-1)<<pos
                        pos+=rr[gi]
                res.add(mask); return
            for gv in range(left+1): rec(idx+1,left-gv,gaps+[gv])
        rec(0,extra,[])
    return res

def fv(dom):
    a=FULL; o=0
    for m in dom: a&=m; o|=m
    return a, FULL^o

def propagate(rows,cols,quads,dg,qcol,qrow,limit=None):
    # returns True ok, False fail
    while True:
        changed=False
        # forced cell propagation
        for i in range(N):
            f1,f0=fv(rows[i])
            if not rows[i]: return False
            m=f1
            while m:
                lb=m&-m; j=lb.bit_length()-1; m^=lb
                nc=[x for x in cols[j] if (x>>i)&1]
                if len(nc)!=len(cols[j]):
                    if not nc: return False
                    cols[j]=nc; changed=True
            m=f0
            while m:
                lb=m&-m; j=lb.bit_length()-1; m^=lb
                nc=[x for x in cols[j] if not ((x>>i)&1)]
                if len(nc)!=len(cols[j]):
                    if not nc: return False
                    cols[j]=nc; changed=True
        for j in range(N):
            f1,f0=fv(cols[j])
            if not cols[j]: return False
            m=f1
            while m:
                lb=m&-m; i=lb.bit_length()-1; m^=lb
                nr=[x for x in rows[i] if (x>>j)&1]
                if len(nr)!=len(rows[i]):
                    if not nr: return False
                    rows[i]=nr; changed=True
            m=f0
            while m:
                lb=m&-m; i=lb.bit_length()-1; m^=lb
                nr=[x for x in rows[i] if not ((x>>j)&1)]
                if len(nr)!=len(rows[i]):
                    if not nr: return False
                    rows[i]=nr; changed=True
        # global bound propagation: quadrants
        for q in range(4):
            cm=qcol[q]
            rlo,rhi=(0,12) if q in (0,1) else (12,24)
            cons=[]
            for i in range(N):
                dom=rows[i]
                if rlo<=i<rhi:
                    lo=min(PC[p&cm] for p in dom); hi=max(PC[p&cm] for p in dom)
                else:
                    lo=hi=0
                cons.append((lo,hi))
            Slo=sum(x[0] for x in cons); Shi=sum(x[1] for x in cons)
            T=quads[q]
            if T<Slo or T>Shi: return False
            for i in range(N):
                dom=rows[i]; lo,hi=cons[i]
                if not (rlo<=i<rhi): continue
                nd=[p for p in dom if T-PC[p&cm] >= Slo-lo and T-PC[p&cm] <= Shi-hi]
                if len(nd)!=len(dom):
                    if not nd: return False
                    rows[i]=nd; changed=True
        # diagonals
        for di in range(2):
            T=dg[di]
            cons=[]
            for i in range(N):
                dom=rows[i]; bit=(i if di==0 else N-1-i)
                lo=min((p>>bit)&1 for p in dom); hi=max((p>>bit)&1 for p in dom)
                cons.append((lo,hi))
            Slo=sum(x[0] for x in cons); Shi=sum(x[1] for x in cons)
            if T<Slo or T>Shi: return False
            for i in range(N):
                dom=rows[i]; lo,hi=cons[i]; bit=(i if di==0 else N-1-i)
                nd=[p for p in dom if T-((p>>bit)&1) >= Slo-lo and T-((p>>bit)&1) <= Shi-hi]
                if len(nd)!=len(dom):
                    if not nd: return False
                    rows[i]=nd; changed=True
        if not changed: return True

def solve(d, timeout=500):
    rows=[list(patterns(l)) for l in d['rows']]
    cols=[list(patterns(l)) for l in d['columns']]
    quads=d['quadrants']; dg=d['diagonals']
    qcol=[( ((1<<12)-1) if q in (0,2) else (FULL^((1<<12)-1)) ) for q in range(4)]
    t0=time.time()
    nodes=[0]
    import sys
    sys.setrecursionlimit(10000)
    def dfs(rows,cols):
        nodes[0]+=1
        if nodes[0]%100==0 and time.time()-t0>timeout: raise TimeoutError
        if not propagate(rows,cols,quads,dg,qcol,None): return None
        # find line with smallest domain >1
        best=None
        for i in range(N):
            if len(rows[i])>1 and (best is None or len(rows[i])<best[0]): best=(len(rows[i]),'r',i)
        for j in range(N):
            if len(cols[j])>1 and (best is None or len(cols[j])<best[0]): best=(len(cols[j]),'c',j)
        if best is None:
            return rows,cols
        _,typ,idx=best
        if typ=='r':
            for p in rows[idx]:
                r2=[list(x) for x in rows]; c2=[list(x) for x in cols]
                r2[idx]=[p]
                res=dfs(r2,c2)
                if res is not None: return res
        else:
            for p in cols[idx]:
                r2=[list(x) for x in rows]; c2=[list(x) for x in cols]
                c2[idx]=[p]
                res=dfs(r2,c2)
                if res is not None: return res
        return None
    try:
        res=dfs(rows,cols)
    except TimeoutError:
        print("timeout nodes",nodes[0]); return None
    return res,nodes[0]

if __name__=='__main__':
    byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs=lib.parse(lib.decrypt(byseq,18,'\n'.join(state['17']).encode(),b'PI'))
    d=json.loads(cs[0][1]['damaged-clues.json'])
    t0=time.time()
    out=solve(d,timeout=500)
    print("solved?" , out is not None, "time",time.time()-t0)
    if out:
        (rows,cols),nodes=out
        print("nodes",nodes)
        assert all(len(r)==1 for r in rows)
        board="".join("".join(str((rows[i][0]>>j)&1) for j in range(N)) for i in range(N))
        print(board)
        open('/home/thinh/ctf/bypassctf/scratch/16/tools/nonogram18_board_cp.txt','w').write(board)
