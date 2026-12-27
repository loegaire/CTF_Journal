import json, random, itertools
d=json.load(open('scratch/archive/folio04.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
w=o['width']; traces=o['traces']; capture=o['capture']; maxf=o['max_faults_per_output_bit']
print('width',w,'traces',len(traces),'capture',len(capture),'maxf',maxf)
# GF2 linear solve of A x = b, A list of ints bitmask (w+1 bits, last bit constant coeff), b bits; return solution vector as int over unknowns
def solve_gf2(rows, rhs, nunk):
    # rows masks over nunk; augment rhs into bit nunk
    basis={}
    aug=[rows[i] | (rhs[i]<<nunk) for i in range(len(rows))]
    for r in aug:
        x=r
        while x & ((1<<nunk)-1):
            pv=(x & ((1<<nunk)-1)).bit_length()-1
            if pv in basis: x^=basis[pv]
            else: basis[pv]=x; break
        else:
            if (x>>nunk)&1: return None
    if len(basis)<nunk: return None
    sol=0
    for pv in sorted(basis):
        row=basis[pv]; par=((row & ((1<<pv)-1)) & sol).bit_count()&1
        val=((row>>nunk)&1)^par
        if val: sol|=1<<pv
    return sol
random.seed(0)
masks=[]; consts=[]
xs=[t[0] for t in traces]; ys=[t[1] for t in traces]
for j in range(w):
    ybit=[(y>>j)&1 for y in ys]
    found=None
    for trial in range(10000):
        sub=random.sample(range(len(traces)),w+1)
        rows=[xs[i] | (1<<w) for i in sub]  # coeffs: x bits 0..w-1, const bit w -> nunk w+1
        rhs=[ybit[i] for i in sub]
        sol=solve_gf2(rows,rhs,w+1)
        if sol is None: continue
        mask=sol & ((1<<w)-1); const=(sol>>w)&1
        good=sum(1 for x,y in traces if (((mask & x).bit_count()&1)^const)==((y>>j)&1))
        if good>=len(traces)-maxf:
            found=(mask,const,good); break
    if not found:
        print('FAILED output bit',j); continue
    masks.append(found[0]); consts.append(found[1])
    print('outbit',j,'mask',bin(found[0]),'const',found[1],'good',found[2])
print('masks done',len(masks))
# invert 20x20 M over GF2: M rows masks[j]; y = M x ^ c
# build augmented matrix solving M x = y^c via gauss on columns; find inverse by solving for basis vectors
def solve_sys(rows, rhs, n):
    # rows list masks length n, rhs list bits length n
    M=[rows[i] | (rhs[i]<<n) for i in range(n)]
    for col in range(n):
        pv=next((i for i in range(col,n) if (M[i]>>col)&1),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        for i in range(n):
            if i!=col and ((M[i]>>col)&1): M[i]^=M[col]
    return [((M[i]>>n)&1) for i in range(n)]
# inverse matrix rows: inv[i] gives x_i as linear combo of y bits; solve M^T? Using rows=masks, solving M x = b gives x.
# We need x for each capture y: b_j = y_j ^ c_j
def inv_apply(y):
    b=[((y>>j)&1)^consts[j] for j in range(w)]
    xbits=solve_sys(masks,b,w)
    if xbits is None: return None
    val=0
    for i,bit in enumerate(xbits):
        if bit: val|=1<<i
    return val
# verify calibration (good traces)
print('check capture len',len(capture))
outs=[inv_apply(y) for y in capture]
print('all invertible',all(o is not None for o in outs))
ans=','.join(f'{v:05x}' for v in outs)
print('ANSWER',ans)
open('scratch/archive/rec4_0_answer.txt','w').write(ans)
# also verify roundtrip for calibration traces: compute mask x + const == y mostly
# show first few
print('outs first5',outs[:5])
