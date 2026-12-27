import sys, json, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq26_projection_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq26_notices_answer.txt').read().strip()
blocks=chain.get_seq(27,prev)
rec,files=blocks[0]; fd={n:d for n,d in files}
o=json.loads(fd['observations.json'])
W=o['width']; probes=o['probes']; target=o['target']; want=o['answer_sha256']
print("width",W,"probes",len(probes),"target",len(target),"packing",o['packing'])
def bits(x,n): return [(x>>i)&1 for i in range(n)]
# GF(2) consistency check: does there exist vector a with M a = y over GF(2)?
def gf2_consistent(rows, ys, ncols):
    # rows: list of ints bitmask over ncols, ys: list of 0/1
    basis={}
    for r,y in zip(rows,ys):
        while r:
            p=r.bit_length()-1
            if p in basis:
                br,by=basis[p]; r^=br; y^=by
            else:
                basis[p]=(r,y); break
        else:
            if y: return False
    return True
def solve_gf2(rows, ys, ncols):
    # returns one solution vector (list) or None
    basis={}
    for r,y in zip(rows,ys):
        rr, yy = r, y
        while rr:
            p=rr.bit_length()-1
            if p in basis:
                br,by=basis[p]; rr^=br; yy^=by
            else:
                basis[p]=(rr,yy); break
        else:
            if yy: return None
    # back-substitute: free vars 0
    sol=0
    for p in sorted(basis):
        br,by=basis[p]
        # br has highest bit p; lower bits possibly
        val=by ^ ((br & sol).bit_count()&1)
        if val: sol |= (1<<p)
    return sol
params=[None]*W  # (const, linear_mask, quad_pair)
for i in range(W):
    xs=[[ (p[0]>>j)&1 for j in range(W)] for p in probes]
    ys=[(p[1]>>i)&1 for p in probes]
    # feature: x_i always, constant, x_0..x_{i-1}, plus optional quad
    # build candidate
    cands=[None] if i<2 else [(p,q) for p in range(i) for q in range(p+1,i)]
    found=[]
    for qp in cands:
        # columns: x_i (bit i), const, x_j for j<i, quad
        colidx=[i, W] + list(range(i)) + ([W+1] if qp else [])
        ncols=len(colidx)
        rows=[]; yv=[]
        for k,(inp,out) in enumerate(probes):
            xb=[(inp>>j)&1 for j in range(W)]
            rv=0
            for ci,cix in enumerate(colidx):
                if cix==i: v=xb[i]
                elif cix==W: v=1
                elif cix==W+1: v=xb[qp[0]]&xb[qp[1]]
                else: v=xb[cix]
                if v: rv |= (1<<ci)
            rows.append(rv); yv.append((out>>i)&1)
        if gf2_consistent(rows,yv,ncols):
            sol=solve_gf2(rows,yv,ncols)
            found.append((qp, sol, ncols, colidx))
            if len(found)>3: break
    if len(found)!=1:
        print("bit",i,"candidates found:",len(found), [f[0] for f in found][:5])
    if found:
        qp,sol,ncols,colidx=found[0]
        # decode sol: bit0 = coeff of x_i (should be 1), bit1 = const, next i bits linear x_0..x_{i-1}, optional quad coeff
        xi_coeff=(sol>>0)&1; const=(sol>>1)&1
        lin=[(sol>>(2+j))&1 for j in range(i)]
        quadc=(sol>>(2+i))&1 if qp else None
        params[i]=(const,lin,qp,quadc,xi_coeff)
        if xi_coeff!=1: print(" WARN xi coeff !=1 at bit",i)
# check all probes reproduce
def fwd(x):
    out=0
    for i in range(W):
        const,lin,qp,quadc,xi=params[i]
        v=((x>>i)&1) ^ const
        for j in range(i):
            if lin[j] and ((x>>j)&1): v^=1
        if qp and ((x>>qp[0])&1) and ((x>>qp[1])&1): v^=1
        if v: out |= (1<<i)
    return out
bad=sum(1 for inp,out in probes if fwd(inp)!=out)
print("reproduction mismatches:",bad,"of",len(probes))
for i in range(W):
    const,lin,qp,quadc,xi=params[i]
    print(f"bit {i:2d}: const={const} lin={''.join(map(str,lin))} quad={qp} quadc={quadc}")
# invert target
def inv(y):
    x=0
    for i in range(W):
        const,lin,qp,quadc,xi=params[i]
        # y_i = x_i ^ known
        known=const
        for j in range(i):
            if lin[j] and ((x>>j)&1): known^=1
        if qp and ((x>>qp[0])&1) and ((x>>qp[1])&1): known^=1
        xi_bit=((y>>i)&1)^known
        if xi_bit: x |= (1<<i)
    return x
msgs=[]
for t in target:
    x=inv(t)
    assert fwd(x)==t
    msgs.append(x)
    print("target",hex(t),"-> input",hex(x),x.to_bytes(3,'little'))
raw=b"".join(x.to_bytes(3,'little') for x in msgs)
print("raw bytes:",raw)
raw2=raw.rstrip(b'\x00')
print("stripped:",raw2)
print("sha256:",hashlib.sha256(raw2).hexdigest(),"want",want,"match",hashlib.sha256(raw2).hexdigest()==want)
