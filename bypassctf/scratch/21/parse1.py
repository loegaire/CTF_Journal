import struct, zlib, hashlib, collections, json
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
def sec(i): return d[i*512:(i+1)*512]
def is_magic(s,m): return s[:4]==m

clk=[]; hix=[]; plf=[]
for i in range(N):
    s=sec(i)
    if s[:4]==b'CLK2':
        med=s[4]; ref=struct.unpack('>I',s[5:9])[0]; loc=struct.unpack('>I',s[9:13])[0]
        clk.append((i,med,ref,loc))
    elif s[:4]==b'HIX2':
        seq=struct.unpack('>H',s[4:6])[0]; tick=struct.unpack('>I',s[6:10])[0]
        idb=s[10:18]; prev=s[18:50]; sha=s[50:82]; crc=s[82:86]
        hix.append((i,seq,tick,idb,prev,sha,crc,s))
    elif s[:4]==b'PLF2':
        med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
        plf.append((i,med,loc,frag,s))

print("counts clk,hix,plf", len(clk),len(hix),len(plf))
print("CLK records:")
for c in sorted(clk, key=lambda x:(x[1],x[2])):
    print(c[0], "med",c[1],"ref",c[2],"loc",c[3],"loc-ref",c[3]-c[2])
