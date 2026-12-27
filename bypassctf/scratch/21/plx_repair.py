import struct, zlib, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
bad=[]; good=0
for i in range(N):
    s=d[i*512:(i+1)*512]
    if s[:4]!=b'PLX4': continue
    seq,part,parts,size=struct.unpack('>HHHH',s[4:12])
    if zlib.crc32(s[:12+size])&0xffffffff==struct.unpack('>I',s[12+size:16+size])[0]:
        good+=1
    else:
        bad.append((i,seq,part,parts,size))
print("good",good,"bad",len(bad))
print("bad sectors:",bad[:30])
# try repair by XOR 0x58 single byte in header/data region
def try_repair(s):
    size=struct.unpack('>H',s[10:12])[0]
    tv=struct.unpack('>I',s[12+size:16+size])[0]
    hits=[]
    for pos in range(0,12+size):
        b=bytearray(s[:12+size]); b[pos]^=0x58
        if zlib.crc32(bytes(b))&0xffffffff==tv: hits.append(('xor58',pos))
    return hits,size
for i,seq,part,parts,size in bad[:20]:
    s=d[i*512:(i+1)*512]
    hits,sz=try_repair(s)
    print("sec",i,"seq",seq,"part",part,"parts",parts,"size",size,"repairs",hits)
