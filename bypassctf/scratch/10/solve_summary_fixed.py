import sys, itertools, time
sys.path.insert(0,'scratch/10')
bs=bytearray(open('scratch/10/bbsram_0x3000.bin','rb').read())
img=open('scratch/10/recon_2.bin','rb').read()
TA=list(img[0x1700:0x1800]); invTA=[0]*256
for i,v in enumerate(TA): invTA[v]=i
T=[0x06,0x0D,0x00,0x0A,0x08,0x01,0x0C,0x04,0x0F,0x03,0x0B,0x09,0x02,0x0E,0x05,0x07]
def rotl(x): return ((x<<1)|(x>>7))&0xFF
def crc8(data):
    crc=0xA5
    for b in data:
        x=b^crc
        for _ in range(8):
            x=((x<<1)^0x07)&0xFF if x&0x80 else (x<<1)&0xFF
        crc=x
    return crc
def inv_record(rec, serial, prev):
    slo=serial&0xFF; shi=(serial>>8)&0xFF
    out=[]
    for i in range(4):
        lo=rec[3+2*i]; hi=rec[4+2*i]; R4=0x11*i
        ilo=invTA[lo]; dlo=(ilo-slo-R4)&0xFF; t=(ilo-R4)&0xFF; C2=1 if (t+R4)>255 else 0
        ihi=invTA[hi]; dhi=((ihi-R4-C2)&0xFF)^lo^shi
        p=prev[i]; pl=p&0xFF; ph=(p>>8)&0xFF
        rl=(pl+dlo)&0xFF; cy=1 if pl+dlo>255 else 0
        rh=(ph+dhi+cy)&0xFF
        out.append(rl|(rh<<8))
    return out
def get_rec(b, slot):
    sl=b[16*slot:16*slot+16]
    return bytes(sl[T[r]] for r in range(1,16))
def slot_of(serial): return ((serial&0xFF)*0x1D+0x13)&0x3F
def chain_raw(serial_start, upto_serial, b):
    hist=[0,0,0,0]; s=serial_start
    while True:
        serial=s&0xFFFF
        rec=get_rec(b,slot_of(serial))
        raws=inv_record(rec,serial,hist)
        if serial==upto_serial: return raws
        hist=raws; s+=1
a1_solved=[bs[a-0x3000] for a in [0x3368,0x336F,0x31EC,0x31EB,0x3068,0x306B]]
def W(i,x): return (x<<8)|(a1_solved[i]^rotl(x))
def f(S):
    lo=S&0xFF; hi=(S>>8)&0xFF; C=1 if S>0xFFFF else 0
    return (rotl(hi)^lo)&0xFF, C
def g(S,Cprev):
    lo=S&0xFF; hi=(S>>8)&0xFF; C=1 if S>0xFFFF else 0
    return ((((lo^hi)&0x0F) + 0x20*C + 0x10*Cprev)&0xFF), C
T34,T35,T36,T37,T38,T39=0xF6,0x14,0xA8,0x2B,0xE0,0x3D
t0=time.time()
# Precompute W values
Ws=[[W(i,x) for x in range(256)] for i in range(6)]
E1=[]
for x0 in range(256):
    w0=Ws[0][x0]
    for x3 in range(256):
        v,C=f(w0+Ws[3][x3])
        if v==T34: E1.append((x0,x3,C))
print('E1',len(E1))
E3=[]
for x2 in range(256):
    w2=Ws[2][x2]
    for x5 in range(256):
        v,C=f(w2+Ws[5][x5])
        if v==T36: E3.append((x2,x5,C))
print('E3',len(E3))
E4_map={}
for x3 in range(256):
    w3=Ws[3][x3]
    for C25 in (0,1):
        lst=[]
        for x4 in range(256):
            v,C=g(w3+Ws[4][x4]+C25,C25)
            if v==T37: lst.append(x4)
        E4_map[(x3,C25)]=lst
print('E4 avg',sum(len(v) for v in E4_map.values())/len(E4_map))
E5_map={}
for x4 in range(256):
    w4=Ws[4][x4]
    lst=[]
    for x1 in range(256):
        v,C=f(w4+Ws[1][x1])
        if v==T38: lst.append((x1,C))
    E5_map[x4]=lst
print('E5 avg',sum(len(v) for v in E5_map.values())/len(E5_map))
# E2 check and E6 check as functions
E2set=set()
for x0 in range(256):
    pass
# E2 depends on C03; precompute per C03
E2_by_C03={0:set(),1:set()}
for C03 in (0,1):
    for x1 in range(256):
        w1=Ws[1][x1]
        for x2 in range(256):
            v,C=g(w1+Ws[2][x2]+C03,C03)
            if v==T35: E2_by_C03[C03].add((x1,x2))
print('E2 sizes',[len(E2_by_C03[c]) for c in (0,1)])
E6_by_C41={0:set(),1:set()}
for C41 in (0,1):
    for x5 in range(256):
        w5=Ws[5][x5]
        for x0 in range(256):
            v,C=g(w5+Ws[0][x0]+C41,C41)
            if v==T39: E6_by_C41[C41].add((x5,x0))
sols=[]
for x0,x3,C03 in E1:
    for x2,x5,C25 in E3:
        for x4 in E4_map[(x3,C25)]:
            for x1,C41 in E5_map[x4]:
                if (x1,x2) in E2_by_C03[C03] and (x5,x0) in E6_by_C41[C41]:
                    sols.append((x0,x1,x2,x3,x4,x5))
print('total summary solutions',len(sols),'elapsed',round(time.time()-t0,1))
# now filter with record CRCs
prev_0006=chain_raw(0x0000,0x0006,bs)
prev_000E=chain_raw(0x0008,0x000E,bs)
prev_FFFE=chain_raw(0xFFF8,0xFFFE,bs)
targets=[(0x0007,30,prev_0006),(0x000F,6,prev_000E),(0xFFFF,54,prev_FFFE)]
addrs2=[0x3361,0x3363,0x31E4,0x31E9,0x3061,0x3069]
a1_addrs=[0x3368,0x336F,0x31EC,0x31EB,0x3068,0x306B]
counts=[0,0,0]; combo=0
for xs in sols:
    b=bytearray(bs)
    for i in range(6):
        b[addrs2[i]-0x3000]=xs[i]
        b[a1_addrs[i]-0x3000]=a1_solved[i]^rotl(xs[i])
    passes=[]
    for ti,(serial,slot,prev) in enumerate(targets):
        rec=get_rec(b,slot); raws=inv_record(rec,serial,prev)
        data=bytes([rec[0],rec[1],rec[2]])+b''.join(x.to_bytes(2,'little') for x in raws)+bytes([rec[11],rec[12],rec[14]])
        ok=(crc8(data)==rec[13]); passes.append(ok)
        if ok: counts[ti]+=1
    if all(passes): combo+=1
print('per-record pass counts',counts,'all-three',combo)
allpass=[]
for xs in sols:
    b=bytearray(bs)
    for i in range(6):
        b[addrs2[i]-0x3000]=xs[i]
        b[a1_addrs[i]-0x3000]=a1_solved[i]^rotl(xs[i])
    ok_all=True
    for serial,slot,prev in targets:
        rec=get_rec(b,slot); raws=inv_record(rec,serial,prev)
        data=bytes([rec[0],rec[1],rec[2]])+b''.join(x.to_bytes(2,'little') for x in raws)+bytes([rec[11],rec[12],rec[14]])
        if crc8(data)!=rec[13]: ok_all=False;break
    if ok_all: allpass.append(xs)
print('allpass count',len(allpass))
for xs in allpass[:10]: print(' ', [f'{v:02X}' for v in xs])
