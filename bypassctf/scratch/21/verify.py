import struct, zlib, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
def sec(i): return d[i*512:(i+1)*512]

hix=collections.defaultdict(list)
for i in range(N):
    s=sec(i)
    if s[:4]==b'HIX2':
        seq=struct.unpack('>H',s[4:6])[0]
        hix[seq].append((i,s))

# build prev->candidate map for next seq
chosen=[]
for seq in range(24):
    cands=hix[seq]
    if seq<23:
        nxt_prev=set(s[18:50] for i,s in hix[seq+1])
        matches=[(i,s) for i,s in cands if s[50:82] in nxt_prev]
    else:
        matches=cands
    print("seq",seq,"n_next_prev", len(nxt_prev) if seq<23 else '-', "matches", [(i, s[50:82].hex()[:16]) for i,s in matches])
    assert len(matches)==1, (seq, matches)
    chosen.append(matches[0])

print("\nchosen sectors:", [c[0] for c in chosen])
# verify chain
for k in range(23):
    assert chosen[k][1][50:82]==chosen[k+1][1][18:50], k
print("chain verified")
# check sha of record 23 is referenced anywhere?
lastsha=chosen[23][1][50:82]
print("seq23 sha:", lastsha.hex())
print("records whose prev==seq23sha:", [(seq,i) for seq in hix for i,s in hix[seq] if s[18:50]==lastsha])
# check ids/tick across candidates per seq
for seq in range(24):
    ids=set(s[10:18] for i,s in hix[seq]); ticks=set(struct.unpack('>I',s[6:10])[0] for i,s in hix[seq])
    print(seq,"ids",len(ids),[x.hex() for x in ids],"ticks",ticks)

# CRC hunting on chosen seq0 record
s=chosen[0][1]
print("\nseq0 chosen sec", chosen[0][0])
for name,t in [('crc@82',s[82:86]),('crc@508',s[508:512])]:
    tv=struct.unpack('>I',t)[0]
    hits=[]
    for a in range(0,60):
        for b in range(400,513):
            if zlib.crc32(s[a:b])&0xffffffff==tv: hits.append((a,b))
    print(name,t.hex(),"hits",hits[:20], "n=",len(hits))
