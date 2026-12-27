import sys, json, random, zlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note6(note, verbose=False):
    lj=[e for e in note['evidence'] if e['name']=='logic-samples.json'][0]['json']
    ex=lj['examples']; ct=lj['ciphertext']; crc=lj['crc32']
    # monomial basis: 1 + x_i + x_i x_j over 8 bits; bit0 = LSB
    basis=[]
    for i in range(8): basis.append(1<<i)
    for i in range(8):
        for j in range(i+1,8): basis.append((1<<i)|(1<<j))
    NB=len(basis)  # 36 (no constant term; add separately)
    cols=basis+[0]  # last = constant
    N=37
    def feat(x):
        v=0
        for k,c in enumerate(cols):
            if c==0: v|=(1<<k)
            elif (x & c)==c: v|=(1<<k)
        return v
    feats=[feat(x) for x,_ in ex]
    def gf2_solve(eqs):
        # eqs: list of (mask, rhs); find solution or None (unique if full rank)
        basis_={}; 
        for mask,rhs in eqs:
            while mask:
                p=mask.bit_length()-1
                if p in basis_:
                    bm,br=basis_[p]; mask^=bm; rhs^=br
                else:
                    basis_[p]=(mask,rhs); break
            else:
                if rhs: return None
        if len(basis_)<N: return None
        x=0
        for p in sorted(basis_):
            mask,rhs=basis_[p]
            v=rhs
            m=mask & ~(1<<p)
            v ^= bin(m & x).count('1')&1
            if v: x|=(1<<p)
        return x
    funcs=[]
    for b in range(8):
        eqs_all=[]
        for k,(x,y) in enumerate(ex):
            eqs_all.append((feats[k], (y>>b)&1))
        random.seed(100+b)
        got=None
        for attempt in range(200):
            idx=random.sample(range(len(ex)), N)
            c=gf2_solve([eqs_all[k] for k in idx])
            if c is None: continue
            bad=sum(1 for k in range(len(ex)) if (bin(feats[k]&c).count('1')&1)!=((ex[k][1]>>b)&1))
            if got is None or bad<got[1]: got=(c,bad)
            if got[1]<=6: break
        funcs.append(got)
        if verbose: print(f'bit {b}: mismatches={got[1]}')
    # build permutation
    P={}
    for x in range(256):
        v=0
        for b in range(8):
            if bin(feats[0]&0).count('1'): pass
        funcs_b=funcs
    def f(x,b):
        c=funcs[b][0]
        return bin(feat(x)&c).count('1')&1
    Pmap=[0]*256
    for x in range(256):
        v=0
        for b in range(8): v |= f(x,b)<<b
        Pmap[x]=v
    bij = len(set(Pmap))==256
    if verbose: print('bijection:', bij)
    inv=[0]*256
    for x,v in enumerate(Pmap): inv[v]=x
    pt=bytes(inv[c] for c in ct)
    ok=zlib.crc32(pt)==crc
    if verbose: print('crc ok:', ok, 'plaintext:', pt[:80])
    return pt, Pmap, bij, ok, funcs
