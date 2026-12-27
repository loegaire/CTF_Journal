import json, itertools, time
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

def extract_nibs(bits, boff, pos, revpos, revcw):
    bb=bits[boff:]
    n=len(bb)//7
    out=[]
    for i in range(n):
        cw=bb[i*7:(i+1)*7]
        if revcw: cw=cw[::-1]
        p=pos[::-1] if revpos else pos
        v=0
        for j in p: v=(v<<1)|cw[j]
        out.append(v)
    return out

def pack(nibs, lsb_byte=False):
    if lsb_byte:
        return bytes(((nibs[i]&0xF)|((nibs[i+1]&0xF)<<4)) for i in range(0,len(nibs)-1,2))
    return bytes(((nibs[i]&0xF)<<4)|(nibs[i+1]&0xF) for i in range(0,len(nibs)-1,2))

t0=time.time()
hits=[]
for mpname, fn in maps:
    for lsbn in (False,True):
        v1=conv(b1,fn); v2=conv(b2,fn); v5=conv(b5,fn)
        bits1=bits_of(v1,lsbn); bits2=bits_of(v2,lsbn); bits5=bits_of(v5,lsbn)
        for skip in range(0,13):
            b1s=bits1[skip*4:]; b2s=bits2[skip*4:]; b5s=bits5[skip*4:]
            for boff in range(7):
                for pos in itertools.combinations(range(7),4):
                    for revpos in (False,True):
                        for revcw in (False,True):
                            n1=extract_nibs(b1s,boff,pos,revpos,revcw)
                            n2=extract_nibs(b2s,boff,pos,revpos,revcw)
                            for lsb_byte in (False,True):
                                bs1=pack(n1,lsb_byte); bs2=pack(n2,lsb_byte)
                                if bs1[:2]==b'NR' and bs2[:2]==b'NR':
                                    if bs1[3]==bs2[3] and 1<=bs1[3]<=16 and bs1[4:8]==bs2[4:8]:
                                        hits.append((mpname,lsbn,skip,boff,pos,revpos,revcw,lsb_byte,bs1[:20].hex(),bs2[:20].hex()))
                                        print("STRONG HIT", hits[-1])
print("done in", round(time.time()-t0,1), "s; hits:", len(hits))
