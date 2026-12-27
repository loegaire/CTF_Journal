import sys
bs=open('scratch/10/bbsram_0x3000.bin','rb').read()
img=open('scratch/10/recon_2.bin','rb').read()
TA=list(img[0x1700:0x1800])
print('TA is permutation:', sorted(TA)==list(range(256)))
invTA=[0]*256
for i,v in enumerate(TA): invTA[v]=i
T=[0x06,0x0D,0x00,0x0A,0x08,0x01,0x0C,0x04,0x0F,0x03,0x0B,0x09,0x02,0x0E,0x05,0x07]
def crc8(data):
    crc=0xA5
    for b in data:
        x=b^crc
        for _ in range(8):
            x=((x<<1)^0x07)&0xFF if x&0x80 else (x<<1)&0xFF
        crc=x
    return crc
# collect records
recs=[]
for s in range(64):
    sl=bs[16*s:16*s+16]
    rec=bytes(sl[T[r]] for r in range(1,16))  # 31..3F
    serial=rec[0]|(rec[1]<<8)
    recs.append({'slot':s,'sent':sl[6],'rec':rec,'serial':serial})
recs.sort(key=lambda r:r['serial'])
# invert transform sequentially; history resets when g==0x80
hist=[0,0,0,0]  # previous raw 16-bit per ADC
prev_serial=None
ok=0; bad=0; badlist=[]
for r in recs:
    rec=r['rec']; serial=r['serial']
    slo=serial&0xFF; shi=(serial>>8)&0xFF; g=rec[2]
    if g==0x80:
        hist=[0,0,0,0]
    raw=bytearray()
    for i in range(4):
        new_lo=rec[3+2*i]; new_hi=rec[4+2*i]
        R4=0x11*i
        idx_lo=invTA[new_lo]
        delta_lo=(idx_lo - slo - R4)&0xFF
        t=(idx_lo - R4)&0xFF
        C2=1 if (t+R4)>255 else 0
        idx_hi=invTA[new_hi]
        delta_hi=((idx_hi - R4 - C2)&0xFF) ^ new_lo ^ shi
        prev=hist[i]
        prev_lo=prev&0xFF; prev_hi=(prev>>8)&0xFF
        raw_lo=(prev_lo+delta_lo)&0xFF
        carry=1 if (prev_lo+delta_lo)>255 else 0
        raw_hi=(prev_hi+delta_hi+carry)&0xFF
        cur=raw_lo|(raw_hi<<8)
        hist[i]=cur
        raw.extend([raw_lo,raw_hi])
    r['raw']=bytes(raw)
    # CRC over 31..3D then 3F
    data=bytes([rec[0],rec[1],rec[2]])+bytes(raw)+bytes([rec[11],rec[12],rec[14]])
    calc=crc8(data)
    r['crc_ok']=(calc==rec[13])
    if r['crc_ok']: ok+=1
    else: bad+=1; badlist.append(r['serial'])
print('CRC ok',ok,'bad',bad,'bad serials',[f'{x:04X}' for x in badlist])
for r in recs:
    rec=r['rec']; serial=r['serial']
    print(f"serial={serial:04X} slot={r['slot']:2d} sent={r['sent']:02X} g={rec[2]:02X} raw={r['raw'].hex()} t1={(rec[11]|rec[12]<<8):04X} crc={rec[13]:02X} calcok={r['crc_ok']} cal={rec[14]:02X}")
