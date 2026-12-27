import struct, zlib, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
by=collections.defaultdict(list)
for i in range(N):
    s=d[i*512:(i+1)*512]
    if s[:4]!=b'PLX4': continue
    seq,part,parts,size=struct.unpack('>HHHH',s[4:12])
    ok=zlib.crc32(s[:12+size])&0xffffffff==struct.unpack('>I',s[12+size:16+size])[0]
    by[seq].append((part,parts,size,ok,i))
for seq in sorted(by):
    v=by[seq]
    parts=v[0][1]
    g=[x for x in v if x[3]]; b=[x for x in v if not x[3]]
    # duplicate part numbers?
    cnt=collections.Counter(x[0] for x in v)
    dups={k:c for k,c in cnt.items() if c>1}
    missing=[p for p in range(parts) if p not in cnt]
    # duplicates among good?
    goodcnt=collections.Counter(x[0] for x in g)
    print(f"seq {seq:2d} declared {parts:3d} got {len(v):3d} good {len(g):3d} bad {len(b):2d} dups {len(dups):2d} missing {len(missing):2d} good_dups {sum(1 for k,c in goodcnt.items() if c>1)}")
