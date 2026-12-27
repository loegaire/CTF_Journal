import struct, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
off={0:4311,1:6340}
def xor(a,b): return bytes(x^y for x,y in zip(a,b))
def ham(a,b): return sum(bin(x).count('1') for x in xor(a,b))
g=collections.defaultdict(list)
outl=[]
for i in range(N):
    s=d[i*512:(i+1)*512]
    if s[:4]!=b'PLF2': continue
    med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
    best=None
    for m in (0,1):
        ref=loc-off[m]; seq=round((ref-190000)/1200); delta=ref-(190000+1200*seq)
        if best is None or abs(delta)<abs(best[2]): best=(m,seq,delta,ref)
    m,seq,delta,ref=best
    if abs(delta)<=3:
        g[seq].append((i,m,loc,delta,frag))
    else:
        outl.append((i,med,loc,frag,m,seq,delta))

for seq in sorted(g):
    print("=== seq",seq,"n=",len(g[seq]))
    for i,m,loc,delta,frag in sorted(g[seq], key=lambda x:x[3]):
        print(f"  sec {i:4d} med {m} loc {loc} d {delta:+d} {frag.hex()}")
    fs=[x[4] for x in g[seq]]
    print("  hamming:")
    for a in range(len(fs)):
        print("   ", " ".join(f"{ham(fs[a],fs[b]):3d}" for b in range(len(fs))))
print("outliers:", len(outl))
for o in outl: print(" ",o[:4], "best guess med,seq,delta", o[4:])
