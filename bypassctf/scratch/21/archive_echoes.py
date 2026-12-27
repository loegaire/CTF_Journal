import sys, json, struct, zlib, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from plx import load_plx, decrypt_plx_seq
from plr2 import parse_bundle

by=load_plx()
raw=decrypt_plx_seq(by,1,'DISPATCH-84FB9CCE9CC18DAB6F7C19E1EE1869C4F111ABEA6723CC54')
blocks=parse_bundle(raw)
jh,files=blocks[1]
card=[json.loads(d) for n,d in files if n.endswith('.json')][0]
print("card",card)
frags=[(n,d) for n,d in files if n.endswith('.bin')]
print("num frags",len(frags))

def expand(rle_pairs):
    out=bytearray()
    for count,val in rle_pairs:
        if count==0: return None
        out += bytes([val])*count
    return bytes(out)

def decode_try(hdr, payload):
    """yield (rev,parent,ordinal,plen,crc,plaintext) candidates"""
    out=[]
    # Revision A little-endian: parent:u8, ordinal:u8, payload_length:u16, crc32:u32
    parent,ordinal,plen,crc=struct.unpack('<BBHI',hdr)
    if plen==len(payload) and ordinal<8:
        key=parent ^ ((ordinal*29)&255)
        uw=bytes(b^key for b in payload)
        if len(uw)%2==0:
            pairs=[(uw[i],uw[i+1]) for i in range(0,len(uw),2)]
            d=expand(pairs)
            if d is not None and len(d)>0:
                pt=bytearray(); prev=0
                for x in d: prev^=x; pt.append(prev)
                if zlib.crc32(bytes(pt))&0xffffffff==crc:
                    out.append(('A',parent,ordinal,plen,crc,bytes(pt)))
    # Revision B big-endian: crc32:u32, ordinal:u8, parent:u8, payload_length:u16
    crc,ordinal,parent,plen=struct.unpack('>IBBH',hdr)
    if plen==len(payload) and ordinal<8:
        key=parent ^ ((ordinal*29)&255)
        uw=bytes(b^key for b in payload)
        if len(uw)%2==0:
            pairs=[(uw[i+1],uw[i]) for i in range(0,len(uw),2)]  # (count=byte1, value=byte0)
            d=expand(pairs)
            if d is not None and len(d)>0:
                pt=bytearray(); prev=0
                for x in d: prev^=x; pt.append(prev)
                if zlib.crc32(bytes(pt))&0xffffffff==crc:
                    out.append(('B',parent,ordinal,plen,crc,bytes(pt)))
    return out

cands=[]
for idx,(name,d) in enumerate(frags):
    hdr=d[:8]; payload=d[8:]
    cs=decode_try(hdr,payload)
    for c in cs:
        cands.append((idx,name,c))
print("total qualified candidates:",len(cands))
from collections import Counter
print("by rev:",Counter(c[2][0] for c in cands))
print("per fragment count:",Counter(len(decode_try(d[:8],d[8:])) for n,d in frags))
print("example plaintexts:")
for idx,name,c in cands[:10]:
    print(" ",name,c[0],"par",c[1],"ord",c[2],"crc",hex(c[4]),"ptlen",len(c[5]),repr(c[5][:80]))

# build candidates by ordinal and parent
by_ord={i:[] for i in range(8)}
for idx,name,c in cands:
    by_ord[c[2]].append((idx,name,c))

target_crc=card['terminal_crc32']; nblocks=card['blocks']; target_sha=card['archive_sha256']
print("card constraints: blocks",nblocks,"terminal_crc",hex(target_crc),"sha",target_sha)

# DFS chain: position p, parent_tag required, remaining blocks
solutions=[]
def dfs(pos, parent_tag, chosen):
    if len(solutions)>5: return
    if pos==nblocks:
        last_crc=chosen[-1][2][4]
        if last_crc==target_crc:
            pt=b''.join(x[2][5] for x in chosen)
            if hashlib.sha256(pt).hexdigest()==target_sha:
                solutions.append(chosen[:])
                print("FOUND solution, len",len(pt))
        return
    ordn=pos%8
    for cand in by_ord[ordn]:
        if cand[2][1]!=parent_tag: continue
        chosen.append(cand)
        dfs(pos+1, cand[2][4]&0xff, chosen)
        chosen.pop()
dfs(0,0,[])
print("solutions:",len(solutions))
if solutions:
    sol=solutions[0]
    pt=b''.join(x[2][5] for x in sol)
    print("archive length",len(pt))
    print("plaintext head:",repr(pt[:400]))
    open('/home/thinh/ctf/bypassctf/scratch/21/archive_echoes_answer.txt','wb').write(pt)
    print("sha",hashlib.sha256(pt).hexdigest())
