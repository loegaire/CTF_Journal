import json, numpy as np
d=json.load(open('bursts_symbols.json'))
bursts={item['name']:item['syms'] for item in d}
b1=bursts['burst1']; b2=bursts['burst2']; b5=bursts['burst5']

def pair_from_A(v): return (v>>2, v&3)
def A_val(low,high): return low*4+high
TBL_B={(0,0):1,(0,1):2,(0,2):3,(0,3):0xA,(1,0):4,(1,1):5,(1,2):6,(1,3):0xB,
       (2,0):7,(2,1):8,(2,2):9,(2,3):0xC,(3,0):0xE,(3,1):0,(3,2):0xF,(3,3):0xD}
def B_val(low,high): return TBL_B[(low,high)]
def C_val(low,high): return high*4+low
maps=[('A',A_val),('B',B_val),('C',C_val)]

def conv(syms, fn): return [fn(*pair_from_A(v)) for v in syms]
def bits_of(vals, lsbn):
    bits=[]
    for v in vals:
        rng = range(4) if lsbn else range(3,-1,-1)
        for b in rng: bits.append((v>>b)&1)
    return bits

def rank_gf2(vecs):
    basis=[]
    for v in vecs:
        x=v
        for b in basis:
            hb=b.bit_length()-1
            if (x>>hb)&1: x^=b
        if x: basis.append(x); basis.sort(reverse=True)
    return len(basis)

best=[]
for mpname, fn in maps:
    for lsbn in (False,True):
        for bn, syms in [('b1',b1),('b2',b2),('b5',b5)]:
            for sk in range(0,14):
                bits=bits_of(conv(syms,fn)[sk:],lsbn)
                L=len(bits)
                for N in range(8, L//7+1):
                    for boff in range(7):
                        if boff+7*N>L: continue
                        cws=[]
                        for i in range(N):
                            v=0
                            for c in range(7):
                                v=(v<<1)|bits[boff+c*N+i]
                            cws.append(v)
                        rk=rank_gf2(cws)
                        if rk<=4:
                            best.append((rk,mpname,lsbn,bn,sk,N,boff,len(set(cws))))
                            print("LOW RANK", best[-1])
print("total low-rank:", len(best))
