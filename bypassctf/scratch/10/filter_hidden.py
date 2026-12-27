import sys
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
# compute fixed prev raws for serials 0006, 000E, FFFE by chaining from group starts
def chain_raw(serial_start, upto_serial, b):
    hist=[0,0,0,0]
    s=serial_start
    while True:
        serial=s&0xFFFF
        rec=get_rec(b, None if False else slot_of(serial))
        raws=inv_record(rec,serial,hist)
        if serial==upto_serial: return raws
        hist=raws
        s+=1
def slot_of(serial):
    slo=serial&0xFF
    return (slo*0x1D+0x13)&0x3F
prev_0006=chain_raw(0x0000,0x0006,bs)
prev_000E=chain_raw(0x0008,0x000E,bs)
prev_FFFE=chain_raw(0xFFF8,0xFFFE,bs)
print('prev raws computed')
# target records and serials
targets=[(0x0007,30,prev_0006),(0x000F,6,prev_000E),(0xFFFF,54,prev_FFFE)]
# hidden mapping: x0=0x3361 (slot54 off1=35h adc0 hi), x1=0x3363 (slot54 off3=39h adc2 hi),
# x2=0x31E4 (slot30 off4=37h adc1 hi), x3=0x31E9 (slot30 off9=3Bh adc3 hi),
# x4=0x3061 (slot6 off1=35h adc0 hi), x5=0x3069 (slot6 off9=3Bh adc3 hi)
# pair-first addrs: 0x3368 (slot54 off8=34h adc0 lo) paired with 0x3361;
# 0x336F (slot54 off15=38h adc2 lo) paired with 0x3363;
# 0x31EC (slot30 off12=36h adc1 lo) paired with 0x31E4;
# 0x31EB (slot30 off11=3Ah adc3 lo) paired with 0x31E9;
# 0x3068 (slot6 off8=34h adc0 lo) paired with 0x3061;
# 0x306B (slot6 off11=3Ah adc3 lo) paired with 0x3069
a1_solved=[bs[a-0x3000] for a in [0x3368,0x336F,0x31EC,0x31EB,0x3068,0x306B]]
# check how many solutions from solve_hidden pass all 3 CRC
import itertools, time
def W(i,x): return (x<<8)|(a1_solved[i]^rotl(x))
def f(S):
    lo=S&0xFF; hi=(S>>8)&0xFF; C=1 if S>0xFFFF else 0
    return ((rotl(hi)^lo)&0xFF, C)
def g(S,Cprev):
    lo=S&0xFF; hi=(S>>8)&0xFF; C=1 if S>0xFFFF else 0
    return ((((lo^hi)&0x0F) + 0x20*C + 0x10*Cprev)&0xFF, C)
T34,T35,T36,T37,T38,T39=0xF6,0x14,0xA8,0x2B,0xE0,0x3D
# generate candidate tuples efficiently (allow moderate count)
found=[]
t0=time.time()
# build all (x0,x3) pairs
p03=[]
for x0 in range(256):
    w0=W(0,x0)
    for x3 in range(256):
        v,C=f(w0+W(3,x3))
        if v==T34: p03.append((x0,x3,C))
p034=[]
for x0,x3,C03 in p03:
    w3=W(3,x3)
    for x4 in range(256):
        v,C34=g(w3+W(4,x4)+C03,C03)
        if v==T37: p034.append((x0,x3,x4,C03,C34))
p4=[]
for x0,x3,x4,C03,C34 in p034:
    w4=W(4,x4)
    for x1 in range(256):
        v,C41=f(w4+W(1,x1))
        if v==T38: p4.append((x0,x3,x4,x1,C03,C34,C41))
p5=[]
for x0,x3,x4,x1,C03,C34,C41 in p4:
    w1=W(1,x1)
    for x2 in range(256):
        v,C12=g(w1+W(2,x2)+C41,C41)
        if v==T35: p5.append((x0,x3,x4,x1,x2,C03,C34,C41,C12))
print('p5',len(p5),'elapsed',round(time.time()-t0,1))
# now extend x5 and test summary+CRC
cands=0
for x0,x3,x4,x1,x2,C03,C34,C41,C12 in p5:
    w2=W(2,x2); w0=W(0,x0)
    for x5 in range(256):
        v,C25=f(w2+W(5,x5))
        if v==T36:
            v39,C50=g(W(5,x5)+w0+C41,C41)
            if v39==T39:
                cands+=1
                # apply to copy
                b=bytearray(bs)
                xs=[x0,x1,x2,x3,x4,x5]
                a2_addrs=[0x3361,0x3363,0x31E4,0x31E9,0x3061,0x3069]
                a1_addrs=[0x3368,0x336F,0x31EC,0x31EB,0x3068,0x306B]
                for i in range(6):
                    b[a2_addrs[i]-0x3000]=xs[i]
                    b[a1_addrs[i]-0x3000]=a1_solved[i]^rotl(xs[i])
                ok=True
                for serial,slot,prev in targets:
                    rec=get_rec(b,slot)
                    raws=inv_record(rec,serial,prev)
                    data=bytes([rec[0],rec[1],rec[2]])+b''.join(x.to_bytes(2,'little') for x in raws)+bytes([rec[11],rec[12],rec[14]])
                    if crc8(data)!=rec[13]: ok=False; break
                if ok:
                    found.append(tuple(xs))
print('summary candidates',cands,'CRC-passing',len(found),'elapsed',round(time.time()-t0,1))
for s in found[:20]: print(' FOUND',[f'{v:02X}' for v in s])
