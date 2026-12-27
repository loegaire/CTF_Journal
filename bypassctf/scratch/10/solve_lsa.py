import sys, time
sys.path.insert(0,'scratch/10')
from model import load_capture, build_model

def term_expr(inf):
    # returns list of (col_id, ) for bits? Represent as list of 8 ints (bitmask rows per output bit of the term)
    kind=inf['kind']; nrot=inf['nrot']; refs=inf['refs']
    # first build value expression per bit: list of sets of (addr,bit)
    val=[set() for _ in range(8)]
    if kind=='zero':
        pass
    elif kind=='direct':
        a=refs[0]-0x3000
        for i in range(8): val[i].add((a,i))
    elif kind=='pair':
        a1=refs[0]-0x3000; a2=refs[1]-0x3000
        for i in range(8):
            val[i].add((a1,i))
            # RL(A,1): out bit i = in bit (i-1)%8
            val[i].add((a2,(i-1)%8))
    # apply rotation by nrot: out bit i = in bit (i-nrot)%8
    if nrot:
        val=[val[(i-nrot)%8] for i in range(8)]
    return val

def build_rows(img, mode, mat, cap):
    ti,zeros,pairs,T=build_model(img,mode,mat)
    rows=[]
    for p in cap:
        idx=p['idx']; payload=p['payload']
        for bi in range(8):
            exprs=[term_expr(ti(idx,bi,tk)) for tk in range(3)]
            for i in range(8):
                cols=set()
                for e in exprs: cols ^= e[i]
                mask=0
                for (a,bit) in cols:
                    mask ^= 1<<(a*8+bit)
                rhs=(payload[bi]>>i)&1
                rows.append((mask,rhs))
    return rows

def check_consistency(rows, verbose=True):
    basis={}
    inconsistent=0; maxpiv=0
    for mask,rhs in rows:
        while mask:
            p=mask.bit_length()-1
            if p in basis:
                bm,br=basis[p]
                mask ^= bm; rhs ^= br
            else:
                basis[p]=(mask,rhs); break
        else:
            if rhs: inconsistent+=1
    if verbose: print(' rows',len(rows),'rank',len(basis),'inconsistent',inconsistent)
    return basis, inconsistent

if __name__=='__main__':
    m1=[0xD1,0xB9,0x4B,0x53,0x23,0x3D,0xD7,0x2C]
    m2=[0xD8,0xD4,0x6F,0xA2,0x35,0x93,0xBF,0x91]
    c1=load_capture('artifacts/extracted/10/scope-1.vcd','ch0',4900,0x73)
    c2=load_capture('artifacts/extracted/10/scope-2.vcd','ch1',2450,0xB6)
    print('captures',len(c1),len(c2))
    for cand in [2,3]:
        img=open(f'scratch/10/recon_{cand}.bin','rb').read()
        print('==== candidate',cand)
        for name,mode,mat,cap in [('scope-1',0,m1,c1),('scope-2',1,m2,c2)]:
            t=time.time()
            rows=build_rows(img,mode,mat,cap)
            check_consistency(rows)
            print('  elapsed',round(time.time()-t,1))
