import sys, hashlib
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
# apply hidden solution xs=[x0..x5]
xs=[0xF2,0x52,0x54,0xE8,0xCE,0x5D]
addrs2=[0x3361,0x3363,0x31E4,0x31E9,0x3061,0x3069]
a1_addrs=[0x3368,0x336F,0x31EC,0x31EB,0x3068,0x306B]
# original a1_solved from pre-fix file (which is still scratch/10/bbsram_0x3000.bin, not modified)
orig=bytearray(bs)
a1_solved=[orig[a-0x3000] for a in a1_addrs]
for i in range(6):
    bs[addrs2[i]-0x3000]=xs[i]
    bs[a1_addrs[i]-0x3000]=a1_solved[i]^rotl(xs[i])
open('scratch/10/bbsram_final.bin','wb').write(bs)
# verify all records
records={}
hist=[0,0,0,0]
for serial in list(range(0xFFE8,0x10000))+list(range(0x0000,0x0021)):
    slot=slot_of(serial); rec=get_rec(bs,slot)
    if rec[2]==0x80: hist=[0,0,0,0]
    raws=inv_record(rec,serial,hist); hist=raws
    data=bytes([rec[0],rec[1],rec[2]])+b''.join(x.to_bytes(2,'little') for x in raws)+bytes([rec[11],rec[12],rec[14]])
    ok=crc8(data)==rec[13]
    records[serial]={'slot':slot,'sent':bs[16*slot+6],'rec':rec,'raw':raws,'ok':ok,'cal':rec[14]}
    if not ok or bs[16*slot+6]!=0x5C:
        print(f' serial {serial:04X} slot {slot:2d} sent {bs[16*slot+6]:02X} ok={ok} cal={rec[14]:02X}')
# summarize groups
print('\nGroup status (start serial: all8_present, all_crc_ok, cal set):')
for gs in [0xFFE8,0xFFF0,0xFFF8,0x0000,0x0008,0x0010,0x0018,0x0020]:
    serials=[(gs+i)&0xFFFF for i in range(8)]
    present=all(records[s]['sent']==0x5C for s in serials if s in records)
    ok=all(records[s]['ok'] for s in serials if s in records)
    cals=sorted(set(records[s]['cal'] for s in serials if s in records))
    print(f' {gs:04X}: present={present} crc_ok={ok} cals={[f"{c:02X}" for c in cals]}')
# build digests
def sample(serial):
    r=records[serial]; rec=r['rec']
    return serial.to_bytes(2,'little')+b''.join(x.to_bytes(2,'little') for x in r['raw'])+bytes([rec[11],rec[12]])
def dig(serials):
    data=b''.join(sample(s) for s in serials)
    return hashlib.sha256(data).hexdigest(), len(data)
cands={
 'gen00_complete_0000_0017': list(range(0x0000,0x0018)),
 'single_0010_0017': list(range(0x0010,0x0018)),
 'cal00_block_FFF8_0017': list(range(0xFFF8,0x10000))+list(range(0x0000,0x0018)),
 'genFF_complete_FFE8_FFFF': list(range(0xFFE8,0x10000)),
 'FFE8_FFF7': list(range(0xFFE8,0xFFF8)),
 'FFF0_FFF7': list(range(0xFFF0,0xFFF8)),
 'FFF8_FFFF': list(range(0xFFF8,0x10000)),
 'all_complete_ALL': list(range(0xFFE8,0x10000))+list(range(0x0000,0x0018)),
}
print('\ndigest candidates:')
for name,serials in cands.items():
    h,ln=dig(serials)
    print(f' {name}: n={len(serials)} len={ln} sha256={h}')
