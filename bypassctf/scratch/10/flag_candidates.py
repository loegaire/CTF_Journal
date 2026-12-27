import hashlib, sys
bs=open('scratch/10/bbsram_0x3000.bin','rb').read()
img=open('scratch/10/recon_2.bin','rb').read()
TA=list(img[0x1700:0x1800]); invTA=[0]*256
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
recs={}
for s in range(64):
    sl=bs[16*s:16*s+16]
    rec=bytes(sl[T[r]] for r in range(1,16))
    serial=rec[0]|(rec[1]<<8)
    recs[serial]={'slot':s,'rec':rec,'sent':sl[6],'raw':None,'crc_ok':None}
for serial in sorted(recs):
    r=recs[serial]; rec=r['rec']; slo=serial&0xFF; shi=(serial>>8)&0xFF
    if rec[2]==0x80: hist=[0,0,0,0]
    raws=[]
    for i in range(4):
        lo=rec[3+2*i]; hi=rec[4+2*i]; R4=0x11*i
        ilo=invTA[lo]; dlo=(ilo-slo-R4)&0xFF; t=(ilo-R4)&0xFF; C2=1 if (t+R4)>255 else 0
        ihi=invTA[hi]; dhi=((ihi-R4-C2)&0xFF)^lo^shi
        prev=hist[i]; pl=prev&0xFF; ph=(prev>>8)&0xFF
        rl=(pl+dlo)&0xFF; cy=1 if pl+dlo>255 else 0
        rh=(ph+dhi+cy)&0xFF
        raws.append(rl|(rh<<8)); hist[i]=rl|(rh<<8)
    r['raw']=raws
    data=bytes([rec[0],rec[1],rec[2]])+b''.join(x.to_bytes(2,'little') for x in raws)+bytes([rec[11],rec[12],rec[14]])
    r['crc_ok']=(crc8(data)==rec[13])

def sample_bytes(serial, use_raw=True):
    r=recs[serial]; rec=r['rec']
    ser=serial.to_bytes(2,'little')
    if use_raw:
        adc=b''.join(x.to_bytes(2,'little') for x in r['raw'])
    else:
        adc=rec[3:11]
    t1=bytes([rec[11],rec[12]])
    return ser+adc+t1

def digest(serials, use_raw=True):
    data=b''.join(sample_bytes(s,use_raw) for s in serials)
    return hashlib.sha256(data).hexdigest(), data

cands={}
# main candidate: complete group 0x10..0x17 (raw ADC)
for name,serials in [('grp_0010_0017',list(range(0x10,0x18))),
                     ('grp_0000_0007',list(range(0x00,0x08))),
                     ('grp_0008_000f',list(range(0x08,0x10))),
                     ('grp_ffE8_ffef',list(range(0xFFE8,0xFFF0))),
                     ('grp_fff0_fff7',list(range(0xFFF0,0xFFF8)))]:
    h,d=digest(serials,True)
    print(name,'raw',h,'len',len(d))
    cands[name]=h
    h2,d2=digest(serials,False)
    print(name,'stored',h2)
# all latest-generation complete-by-sentinel groups 0000-0017
h,d=digest(list(range(0x00,0x18)),True); print('0000_0017 raw',h)
h,d=digest(list(range(0x00,0x18)),False); print('0000_0017 stored',h)
# latest generation all sentinel-occupied records 0000..0020 excluding empty
ser=[s for s in range(0x00,0x21) if recs[s]['sent']==0x5C]
print('latest occupied serials',len(ser),[hex(x) for x in ser])
print('latest occupied raw digest',digest(ser,True)[0])
# all crc-ok latest generation records
ser2=[s for s in range(0x00,0x21) if recs[s]['sent']==0x5C and recs[s]['crc_ok']]
print('latest crc-ok serials',len(ser2),[hex(x) for x in ser2])
print('latest crc-ok raw digest',digest(ser2,True)[0])
