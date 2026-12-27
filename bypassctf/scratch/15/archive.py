import struct, sys, zlib, hashlib, json

path=sys.argv[1]
raw=open(path,'rb').read()
pos=12; chunks={}
while pos+8<=len(raw):
    cid=raw[pos:pos+4].decode('ascii','replace'); csz=struct.unpack('<I',raw[pos+4:pos+8])[0]
    chunks[cid]=raw[pos+8:pos+8+csz]; pos+=8+csz+(csz%2)
u16s=struct.unpack('<%dH'%(len(chunks['nARC'])//2), chunks['nARC'])
low=np_vals=[v & 0xF for v in u16s]
stream=bytes(((low[i]<<4)|low[i+1]) for i in range(0,len(low)-1,2))
print("stream len", len(stream))
entries=[]; p=0
while p+4<=len(stream):
    L=struct.unpack('<I',stream[p:p+4])[0]; p+=4
    entries.append(stream[p:p+L]); p+=L
print("entries:", len(entries), "pos", p, "lens first:", [len(e) for e in entries[:10]], "last:", [len(e) for e in entries[-5:]])

def decrypt(seq, prev):
    ct=entries[seq-1]
    seed=b'NR'+struct.pack('>I',seq)+prev.encode('utf-8')
    ks=hashlib.shake_256(seed).digest(len(ct))
    pt=bytes(a^b for a,b in zip(ct,ks))
    return zlib.decompress(pt)

DISPATCH='DISPATCH-8BCA4C20891185CEC89E713653528083E810976A49B54148'
pt=decrypt(1, DISPATCH)
print("entry1 inflated len", len(pt), "head", pt[:64])
json.dump({'pt':pt.hex()}, open('entry01_pt.json','w'))
open('entry01_raw.bin','wb').write(pt)
