import sys
sys.path.insert(0,'scratch/10')
from model import load_capture, build_model
from solve_lsa import build_rows
from solve_bbsram import Basis, solve, bytes_from_sol
from collections import Counter

m1=[0xD1,0xB9,0x4B,0x53,0x23,0x3D,0xD7,0x2C]
m2=[0xD8,0xD4,0x6F,0xA2,0x35,0x93,0xBF,0x91]
c1=load_capture('artifacts/extracted/10/scope-1.vcd','ch0',4900,0x73)
c2=load_capture('artifacts/extracted/10/scope-2.vcd','ch1',2450,0xB6)
img=open('scratch/10/recon_2.bin','rb').read()

cnt1=Counter(p['idx'] for p in c1); cnt2=Counter(p['idx'] for p in c2)
B=Basis()
for cap,mode,mat,cnt in [(c1,0,m1,cnt1),(c2,1,m2,cnt2)]:
    for p in cap:
        if cnt[p['idx']]!=1: continue
        for mask,rhs in build_rows(img,mode,mat,[p]):
            B.add(mask,rhs)
print('unique basis rank',len(B.b),'conflicts',B.conflicts)
base=dict(B.b)
def test_fit(mode,mat,payload,idx):
    overlay={}; conf=0
    for mask,rhs in build_rows(img,mode,mat,[{'idx':idx,'payload':payload}]):
        m=mask; r=rhs
        while m:
            pp=m.bit_length()-1
            if pp in overlay: bm,br=overlay[pp]; m^=bm; r^=br
            elif pp in base: bm,br=base[pp]; m^=bm; r^=br
            else: overlay[pp]=(m,r); break
        else:
            if r: conf+=1
    return conf
good=[]
for name,mode,mat,cap,cnt in [('scope-1',0,m1,c1,cnt1),('scope-2',1,m2,c2,cnt2)]:
    for p in cap:
        if cnt[p['idx']]==1:
            good.append((name,mode,mat,p))
        else:
            if test_fit(mode,mat,p['payload'],p['idx'])==0:
                good.append((name,mode,mat,p))
                print('fit dup',name,hex(p['idx']),round(p['t']/1e6,2))
            else:
                print('bad dup',name,hex(p['idx']),round(p['t']/1e6,2))
print('good packets',len(good))
# build final basis with good packets plus sentinel constraints from bitmap
# bitmap bytes from initial packet: FF FF FF FF DF FF EF FF
bitmap=[0xFF,0xFF,0xFF,0xFF,0xDF,0xFF,0xEF,0xFF]
sentinel={}
for i in range(64):
    bit=(bitmap[i//8]>>(7-(i%8)))&1
    sentinel[i]=0x5C if bit else 0x00
B2=Basis()
for name,mode,mat,p in good:
    for mask,rhs in build_rows(img,mode,mat,[p]):
        B2.add(mask,rhs)
print('after good packets: rank',len(B2.b),'conflicts',B2.conflicts)
# add sentinel constraints (byte at 16*s+6)
for s in range(64):
    addr=16*s+6
    for i in range(8):
        mask=1<<(addr*8+i)
        rhs=(sentinel[s]>>i)&1
        B2.add(mask,rhs)
print('after sentinels: rank',len(B2.b),'conflicts',B2.conflicts)
sol,free=solve(B2)
print('free bits',len(free),'free addrs',sorted(set(0x3000+p//8 for p in free)))
bs=bytes_from_sol(sol)
# save
open('scratch/10/bbsram_0x3000.bin','wb').write(bs)
# record reconstruction
T=[0x06,0x0D,0x00,0x0A,0x08,0x01,0x0C,0x04,0x0F,0x03,0x0B,0x09,0x02,0x0E,0x05,0x07]
def crc8(data):
    crc=0xA5
    for b in data:
        x=b^crc
        for _ in range(8):
            x=((x<<1)^0x07)&0xFF if x&0x80 else (x<<1)&0xFF
        crc=x
    return crc
print('slots:')
for s in range(64):
    sl=bs[16*s:16*s+16]
    sent=sl[6]
    rec=bytes([sl[T[r]] for r in range(1,16)])
    # rec = bytes 31..3F
    serial=rec[0]|(rec[1]<<8)
    gpos=rec[2]
    adc=rec[3:11]
    t1=rec[11]|(rec[12]<<8)
    crc=rec[13]; cal=rec[14]
    # CRC8 from 0480h: over bytes 31..3D and 3F
    calc=crc8(bytes(list(rec[0:13])+[rec[14]]))
    print(f's{s:02d} sent={sent:02X} serial={serial:04X} g={gpos:02X} adc={adc.hex()} t1={t1:04X} crc={crc:02X}({ "OK" if calc==crc else "BAD"}) cal={cal:02X}')
