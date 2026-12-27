import json, random
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq21_binary-calibration.json'))
W=d['width']; traces=d['traces']; capture=d['capture']; maxf=d['max_faults_per_output_bit']
want=len(traces)-maxf
print("width",W,"traces",len(traces),"capture",len(capture),"want",want)
def solve_gf2(rows):
    # rows: ints, bits 0..20 coeffs, bit 21 RHS; 21 unknowns
    M=rows[:]; n=21; r=0; piv=[]
    for col in range(n):
        sel=None
        for i in range(r,len(M)):
            if (M[i]>>col)&1: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        for i in range(len(M)):
            if i!=r and ((M[i]>>col)&1): M[i]^=M[r]
        piv.append(col); r+=1
    # check inconsistency
    for i in range(r,len(M)):
        if (M[i]>>n)&1 and (M[i]&((1<<n)-1))==0: return None
    if len(piv)<n: return None  # underdetermined
    w=0
    for i,col in enumerate(piv):
        if (M[i]>>n)&1: w|=1<<col
    return w
def feature(x):
    return x | (1<<W)
labels=[trace[1] for trace in traces]
feats=[feature(t[0]) for t in traces]
random.seed(7)
masks=[]; consts=[]
for j in range(W):
    ys=[(y>>j)&1 for y in labels]
    best=None
    for trial in range(2000):
        idx=random.sample(range(len(traces)),21)
        rows=[feats[i] | (ys[i]<<21) for i in idx]
        w=solve_gf2(rows)
        if w is None: continue
        # count matches
        cnt=sum(1 for i in range(len(traces)) if (((feats[i]&w).bit_count()&1)==ys[i]))
        if best is None or cnt>best[0]:
            best=(cnt,w)
            if cnt>=want: break
    print("bit",j,"best matches",best[0],"want",want)
    assert best[0]>=want
    w=best[1]
    masks.append(w & ((1<<W)-1)); consts.append((w>>W)&1)
print("masks",[hex(m) for m in masks])
print("consts",consts)
# build matrix rows: output bit j = parity(mask_j & x) ^ c_j
# invert for each capture y: solve for x (20 bits)
def invert(y):
    # equations: parity(mask_j & x) = (y>>j)&1 ^ c_j
    rows=[]
    for j in range(W):
        rhs=((y>>j)&1)^consts[j]
        rows.append(masks[j] | (rhs<<W))
    # solve 20x20 GF2
    M=rows[:]; n=W; r=0; piv=[]
    for col in range(n):
        sel=None
        for i in range(r,len(M)):
            if (M[i]>>col)&1: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        for i in range(len(M)):
            if i!=r and ((M[i]>>col)&1): M[i]^=M[r]
        piv.append(col); r+=1
    if len(piv)<n: return None
    x=0
    for i,col in enumerate(piv):
        if (M[i]>>n)&1: x|=1<<col
    return x
outs=[invert(y) for y in capture]
print("decoded:",outs)
print("any None:",any(o is None for o in outs))
hexes=','.join(f"{o:05x}" for o in outs)
print("ANSWER:",hexes[:200],"...")
print("count",len(outs),"first few",hexes.split(',')[:6])
# verify forward
for y,o in zip(capture,outs):
    for j in range(W):
        assert (((o&masks[j]).bit_count()&1)^consts[j])==((y>>j)&1)
print("forward verification ok")
open('/home/thinh/ctf/bypassctf/scratch/21/seq21_lattice_answer.txt','w').write(hexes)
