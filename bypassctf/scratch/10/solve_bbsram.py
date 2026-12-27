import sys
sys.path.insert(0,'scratch/10')
from model import load_capture, build_model
from solve_lsa import build_rows
from collections import Counter

N=1024*8

class Basis:
    def __init__(self):
        self.b={}
        self.conflicts=0
    def add(self,mask,rhs):
        m=mask; r=rhs
        while m:
            p=m.bit_length()-1
            if p in self.b:
                bm,br=self.b[p]; m^=bm; r^=br
            else:
                self.b[p]=(m,r); return True
        if r: self.conflicts+=1; return False
        return True
    def add_constraint(self, cols_rhs):
        pass

def solve(basis, N=N):
    sol=0
    free=[]
    for p in range(N):
        if p in basis.b:
            m,r=basis.b[p]
            # x_p = r ^ parity((m without p) & sol)
            lower=m ^ (1<<p)
            val = r ^ ((lower & sol).bit_count()&1)
            if val: sol |= (1<<p)
        else:
            free.append(p)
    return sol, free

def bytes_from_sol(sol):
    out=bytearray(1024)
    for a in range(1024):
        for i in range(8):
            if (sol>>(a*8+i))&1: out[a]|=1<<i
    return bytes(out)

if __name__=='__main__':
    m1=[0xD1,0xB9,0x4B,0x53,0x23,0x3D,0xD7,0x2C]
    m2=[0xD8,0xD4,0x6F,0xA2,0x35,0x93,0xBF,0x91]
    c1=load_capture('artifacts/extracted/10/scope-1.vcd','ch0',4900,0x73)
    c2=load_capture('artifacts/extracted/10/scope-2.vcd','ch1',2450,0xB6)
    img=open('scratch/10/recon_2.bin','rb').read()
    B=Basis()
    # use all packets that are consistent: skip duplicate-index second packets
    for name,mode,mat,cap in [('scope-1',0,m1,c1),('scope-2',1,m2,c2)]:
        for p in cap:
            for mask,rhs in build_rows(img,mode,mat,[p]):
                B.add(mask,rhs)
    print('after all packets: rank',len(B.b),'conflicts',B.conflicts,'free',N-len(B.b))
    # now add only first-of-duplicate packets (rebuild cleanly)
    B2=Basis()
    for name,mode,mat,cap in [('scope-1',0,m1,c1),('scope-2',1,m2,c2)]:
        seen=set()
        for p in sorted(cap,key=lambda q:q['t']):
            if p['idx'] in seen: continue
            seen.add(p['idx'])
            for mask,rhs in build_rows(img,mode,mat,[p]):
                B2.add(mask,rhs)
    print('first-of-index only: rank',len(B2.b),'conflicts',B2.conflicts,'free',N-len(B2.b))
    sol,free=solve(B2)
    bs=bytes_from_sol(sol)
    print('free vars',len(free),'free byte addrs',sorted(set(0x3000+p//8 for p in free))[:80])
    # dump slots
    T=[0x06,0x0D,0x00,0x0A,0x08,0x01,0x0C,0x04,0x0F,0x03,0x0B,0x09,0x02,0x0E,0x05,0x07]
    print('slot dump (free vars=0):')
    for s in range(64):
        sl=bs[16*s:16*s+16]
        sent=sl[6]
        # reconstruct record 31..3F: record byte r (31..3F) at slot offset T[r-0x30]
        rec=bytes([sl[T[r-0x30]] for r in range(1,16)])
        print(f'slot {s:2d} sent={sent:02X} rec={rec.hex()}')
