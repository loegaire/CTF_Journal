import struct, zlib, hashlib, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
def sec(i): return d[i*512:(i+1)*512]
def ham(a,b): return bin(int.from_bytes(a^b,'big')).count('1')

clk=[]; hix=[]; plf=[]
for i in range(N):
    s=sec(i)
    if s[:4]==b'CLK2':
        clk.append((i,s[4],struct.unpack('>I',s[5:9])[0],struct.unpack('>I',s[9:13])[0]))
    elif s[:4]==b'HIX2':
        hix.append((i,struct.unpack('>H',s[4:6])[0],struct.unpack('>I',s[6:10])[0],s[10:18],s[18:50],s[50:82],s))
    elif s[:4]==b'PLF2':
        plf.append((i,s[4],struct.unpack('>I',s[5:9])[0],s[9:25],s))

off={}
for med in (0,1):
    vals=[loc-ref for _,m,ref,loc in clk if m==med]
    off[med]=collections.Counter(vals).most_common(1)[0][0]
print("offsets",off)

g=collections.defaultdict(list)
for i,med,loc,frag,s in plf:
    cands=[]
    for m in (0,1):
        ref=loc-off[m]
        seq=(ref-190000)/1200
        delta=ref-(190000+1200*round(seq))
        cands.append((abs(delta),m,ref,round(seq),delta))
    cands.sort()
    _,m,ref,seq,delta=cands[0]
    if med!=m:
        print(f"FIX sec {i}: med {med}->{m} ref {ref} seq {seq} delta {delta:+d}")
    g[seq].append((i,m,loc,ref,delta,frag,s))

print("group counts:", {k:len(v) for k,v in sorted(g.items())})
print("total", sum(len(v) for v in g.values()), "seqs", min(g), max(g))
deltas=collections.Counter(x[4] for v in g.values() for x in v)
print("deltas", sorted(deltas.items()))
for seq in sorted(g):
    print("=== seq",seq)
    for i,med,loc,ref,delta,frag,s in sorted(g[seq], key=lambda x:x[4]):
        print(f" sec {i:4d} med {med} loc {loc} ref {ref} delta {delta:+d} frag {frag.hex()}")
    fs=[x[5] for x in sorted(g[seq], key=lambda x:x[4])]
    print(" pairwise:", [[ham(a,b) for b in fs] for a in fs])
