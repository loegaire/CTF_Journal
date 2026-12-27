#!/usr/bin/env python3
"""43 folio7 cryptogram0: Parity-Coupled Permutation."""
import json, random, hashlib, struct

f=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_rec7.bin"))
o=f["cryptograms"][0]["observations"][0]["json"]
probes=o["probes"]; target=o["target"]; n=len(probes); NB=32; sha=o["answer_sha256"]
xs=[p[0] for p in probes]; ys=[p[1] for p in probes]

def solve_gf2(rows, rhs, nvar):
    rows=rows[:]; rhs=rhs[:]; m=len(rows); piv=[]; r=0
    for c in range(nvar):
        pr=next((i for i in range(r,m) if (rows[i]>>c)&1), None)
        if pr is None: continue
        rows[r],rows[pr]=rows[pr],rows[r]; rhs[r],rhs[pr]=rhs[pr],rhs[r]
        for i in range(m):
            if i!=r and ((rows[i]>>c)&1):
                rows[i]^=rows[r]; rhs[i]^=rhs[r]
        piv.append(c); r+=1
    for i in range(r,m):
        if rows[i]==0 and rhs[i]: return None
    if len(piv)<nvar: return None
    sol=0
    for idx,c in enumerate(piv):
        if rhs[idx]: sol|=1<<c
    return sol

def fit_affine(z, tries=300):
    rng=random.Random(42)
    best=(0,None,None)
    for _ in range(tries):
        idx=rng.sample(range(n), NB+1)
        rows=[xs[i] | (1<<NB) for i in idx]
        rhs=[z[i] for i in idx]
        sol=solve_gf2(rows, rhs, NB+1)
        if sol is None: continue
        a=sol & ((1<<NB)-1); c=(sol>>NB)&1
        cnt=sum(1 for t in range(n) if ((bin(xs[t]&a).count("1")&1)^c)==z[t])
        if cnt>best[0]: best=(cnt,a,c)
    return best

A=[]; C=[]; CNT=[]
for k in range(NB):
    yk=[(ys[t]>>k)&1 for t in range(n)]
    cnt,a,c=fit_affine(yk)
    A.append(a); C.append(c); CNT.append(cnt)
print("matches:", CNT, "total bad:", sum(n-c for c in CNT))
# majority p
p=0
for b in range(NB):
    if sum(1 for a in A if (a>>b)&1) > NB//2: p|=1<<b
print("p:", f"{p:08x}", "weights:", [bin(a^p).count("1") for a in A])
perm=[]
for a in A:
    bits=[b for b in range(NB) if ((a^p)>>b)&1]
    assert len(bits)==1
    perm.append(bits[0])
print("perm:", perm)
assert sorted(perm)==list(range(NB))
# verify formula on probes: y_k = x_perm[k] ^ <p,x> ^ c_k
bad=0
for t in range(n):
    x=xs[t]; y=ys[t]; l=bin(x&p).count("1")&1
    for k in range(NB):
        pred=((x>>perm[k])&1)^l^C[k]
        if pred!=((y>>k)&1): bad+=1
print("probe mismatch bits:", bad)
# decode targets
outs=[b"", b""]
for endian in ("<", ">"):
    out=b""
    for y in target:
        cands=[]
        for u in (0,1):
            x=0
            for k in range(NB):
                bit=((y>>k)&1)^C[k]^u
                x |= bit<<perm[k]
            if (bin(x&p).count("1")&1)==u:
                cands.append(x)
        assert len(cands)==1, cands
        out+=struct.pack(endian+"I", cands[0])
    print(endian, "out:", out)
    print(endian, "sha:", hashlib.sha256(out).hexdigest()==sha)
    if hashlib.sha256(out).hexdigest()==sha:
        open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_folio7_c0.txt","wb").write(out)
