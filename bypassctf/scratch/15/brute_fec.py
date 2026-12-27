import json, itertools
d=json.load(open('bursts_symbols.json'))
bursts={item['name']:item['syms'] for item in d}
b1=bursts['burst1']

# value mappings from A-value (low_idx*4+high_idx)
# map Avalue -> pair index (low,high)
def pair_from_A(v): return (v>>2, v&3)
def A_val(low,high): return low*4+high
def B_val(low,high):
    # physical key labels: '1'=1,'2'=2,'3'=3,'A'=A,'4'=4,'5'=5,'6'=6,'B'=B,'7'=7,'8'=8,'9'=9,'C'=C,'*'=E,'0'=0,'#'=F,'D'=D
    tbl={(0,0):1,(0,1):2,(0,2):3,(0,3):0xA,
         (1,0):4,(1,1):5,(1,2):6,(1,3):0xB,
         (2,0):7,(2,1):8,(2,2):9,(2,3):0xC,
         (3,0):0xE,(3,1):0,(3,2):0xF,(3,3):0xD}
    return tbl[(low,high)]
def C_val(low,high): return high*4+low

maps=[('A',A_val),('B',B_val),('C',C_val)]
def conv(syms, fn):
    return [fn(*pair_from_A(v)) for v in syms]

def bits_of(vals, lsb_nibble):
    bits=[]
    for v in vals:
        if lsb_nibble:
            for b in range(4): bits.append((v>>b)&1)
        else:
            for b in range(3,-1,-1): bits.append((v>>b)&1)
    return bits

def nibs_to_bytes(nibs):
    return bytes(((nibs[i]&0xF)<<4)|(nibs[i+1]&0xF) for i in range(0,len(nibs)-1,2))

def hamming_nibs(bits, pos, revpos):
    n=len(bits)//7
    out=[]
    for i in range(n):
        cw=bits[i*7:(i+1)*7]
        p=list(pos)
        if revpos: p=p[::-1]
        v=0
        for j in p: v=(v<<1)|cw[j]
        out.append(v)
    return out

def check(bs, tag):
    if b'NR' in bs[:20] or bs[:1]==b'\x78' or bs[:2]==b'PK' or b'zlib' in bs:
        print("HIT", tag, bs[:24].hex(), bs[:24])

import sys
for mpname, fn in maps:
    vals=conv(b1, fn)
    for lsbn in (False,True):
        bits=bits_of(vals, lsbn)
        for boff in range(7):
            for pos in itertools.combinations(range(7),4):
                for revpos in (False,True):
                    for revbits in (False,True):
                        bb=bits[boff:]
                        if revbits:
                            bb=[b for i in range(0,len(bb),7) for b in bb[i:i+7][::-1]]
                        nibs=hamming_nibs(bb,pos,revpos)
                        bs=nibs_to_bytes(nibs)
                        check(bs, f"seq map={mpname} lsbn={lsbn} boff={boff} pos={pos} revp={revpos} revb={revbits}")
# column interleaving: N codewords, transmitted column-major
for mpname, fn in maps:
    vals=conv(b1, fn)
    for lsbn in (False,True):
        bits=bits_of(vals, lsbn)
        for N in (50,52,55,48,56):
            for boff in range(7):
                raw=bits[boff:boff+7*N]
                if len(raw)<7*N: continue
                # transmitted column-major -> columns are 7 chunks of N bits
                cols=[raw[c*N:(c+1)*N] for c in range(7)]
                for pos in itertools.combinations(range(7),4):
                    for revpos in (False,True):
                        nibs=[]
                        for i in range(N):
                            cw=[cols[c][i] for c in range(7)]
                            p=list(pos); 
                            if revpos: p=p[::-1]
                            v=0
                            for j in p: v=(v<<1)|cw[j]
                            nibs.append(v)
                        bs=nibs_to_bytes(nibs)
                        check(bs, f"col map={mpname} lsbn={lsbn} N={N} boff={boff} pos={pos} revp={revpos}")
print("search done")
