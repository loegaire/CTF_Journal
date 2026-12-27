import os, collections, struct, zlib
exec(open('/home/thinh/ctf/bypassctf/scratch/21/stripe.py').read().split("group_polys={}")[0])
# redo decode compactly and build blobs
group_polys={}; bad_shards=set()
for tag in sorted(g):
    grp=g[tag]; xs=[s['x'] for s in grp]; polys=[]; errsets=[]
    for c in range(cols):
        ys=[s['vals'][c] for s in grp]
        P,E=bw(xs,ys,deg+1,2,p)
        errs=[i for i in range(len(xs)) if peval(P,xs[i],p)!=ys[i]]
        polys.append(P); errsets.append(tuple(errs))
    cnt=collections.Counter()
    for es in errsets:
        for i in es: cnt[i]+=1
    for i,cc in cnt.items():
        if cc>=cols//2: bad_shards.add(grp[i]['sid'])
    # rows: deg 0..7 each 20 bytes
    blob=bytes(polys[c][d] for d in range(deg+1) for c in range(cols))
    group_polys[tag]=blob
    print("tag",tag,"blob[:24]",blob[:24], "hex",blob[:16].hex())
print("bad shards:",sorted(bad_shards))
# Check frame parsing from each blob (160 bytes): index byte, length byte, chars, crc32, padding
def try_frame(blob):
    idx=blob[0]; ln=blob[1]
    chars=blob[2:2+ln]
    if 2+ln+4>len(blob): return None
    crc=struct.unpack('>I',blob[2+ln:6+ln])[0]
    calc=zlib.crc32(bytes([idx,ln])+chars)&0xffffffff
    pad=blob[6+ln:]
    return idx,ln,chars,crc,calc,pad
for tag in sorted(group_polys):
    r=try_frame(group_polys[tag])
    print("tag",tag,"frame try:", (r[0],r[1],r[2][:50],hex(r[3]),hex(r[4]),r[3]==r[4],len(r[5]),set(r[5])) if r else None)

# assemble chunks in logical order
chunks={}
for tag,blob in group_polys.items():
    idx,ln,chars,crc,calc,pad=try_frame(blob)
    assert crc==calc and set(pad)=={0}
    chunks[idx]=chars.decode('ascii')
text=''.join(chunks[i] for i in sorted(chunks))
print("TEXT len",len(text))
print(text)
ans=text+'|'+','.join(sorted(bad_shards))
print("ANSWER:",ans[:300],"...")
open('/home/thinh/ctf/bypassctf/scratch/21/seq13_stripe_answer.txt','w').write(ans)
