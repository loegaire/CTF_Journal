import sys, struct, zlib, hashlib, itertools
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
h=load_hix(); ch=chosen_hix(h); r=ch[0]; s=r['s']
target=r['sha']
seq=r['seq']; tick=r['tick']; idb=r['id']; prev=r['prev']

payloads={}
for a in (82,86):
    for b in (508,512):
        payloads[f's[{a}:{b}]']=s[a:b]
        payloads[f's[{a}:{b}]^prev']=xor(s[a:b], (prev*((b-a)//32+1))[:b-a])
# also maybe payload is the region excluding a final 4-byte crc somewhere
payloads['s[86:504]']=s[86:504]
payloads['s[86:508]^sha']=xor(s[86:508], s[50:82]*14)
# halves
payloads['s[86:297]|s[297:508]']=s[86:297]+s[297:508]

# field encodings
seq_encs={'u16be':struct.pack('>H',seq),'u16le':struct.pack('<H',seq),'u32be':struct.pack('>I',seq),'u32le':struct.pack('<I',seq),'ascii':str(seq).encode(),'none':b''}
tick_encs={'u32be':struct.pack('>I',tick),'u32le':struct.pack('<I',tick),'ascii':str(tick).encode(),'none':b''}
id_encs={'raw':idb,'hex':idb.hex().encode(),'none':b''}
prev_encs={'raw':prev,'hex':prev.hex().encode(),'none':b''}

found=[]
for pn,pl in payloads.items():
    for sn,se in seq_encs.items():
        for tn,te in tick_encs.items():
            for idn,ie in id_encs.items():
                for prn,pre in prev_encs.items():
                    msgs={
                        'fields+payload': se+te+ie+pre+pl,
                        'magic+fields+payload': b'HIX2'+se+te+ie+pre+pl,
                        'fieldsonly': se+te+ie+pre,
                        'payload+fields': pl+se+te+ie+pre,
                    }
                    for mn,m in msgs.items():
                        if hashlib.sha256(m).digest()==target:
                            found.append((pn,sn,tn,idn,prn,mn))
                            print("HIT",found[-1])
print("total",len(found))

# maybe digest is over payload only
for pn,pl in payloads.items():
    if hashlib.sha256(pl).digest()==target: print("HIT payload only",pn)
# maybe sha field is digest of zlib(payload)? 
for pn,pl in payloads.items():
    try:
        raw=zlib.decompress(pl)
        print("zlib ok",pn,len(raw))
    except Exception: pass
