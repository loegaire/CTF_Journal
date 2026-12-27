import struct, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
off={0:4311,1:6340}
OUT=[]
for i in range(N):
    s=d[i*512:(i+1)*512]
    if s[:4]!=b'PLF2': continue
    med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
    # brute best med
    best=None
    for m in (0,1):
        ref=loc-off[m]; seq=round((ref-190000)/1200); delta=ref-(190000+1200*seq)
        if best is None or abs(delta)<abs(best[2]): best=(m,seq,delta,ref)
    m,seq,delta,ref=best
    if abs(delta)>3 or med!=m:
        OUT.append((i,med,loc,frag.hex(),m,seq,delta,ref))
print("outliers:")
for o in OUT: print(o)
