import json, collections, zlib, hashlib
o=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq17_observations.json'))
rows=o['rows']; tsha=o['answer_sha256']
g=collections.defaultdict(list)
for r in rows: g[r[0]].append(r)
out=[]
for seq in sorted(g):
    vs=g[seq]
    key=vs[0][1]; prev0=vs[0][2]; crc=vs[0][4]
    stored=[]
    for i in range(8):
        cnt=collections.Counter(v[3][i] for v in vs)
        val,c=cnt.most_common(1)[0]
        if c<3: print("weak majority seq",seq,"pos",i,cnt)
        stored.append(val)
    prev=prev0; pt=bytearray()
    for s in stored:
        ch=s ^ prev ^ key
        pt.append(ch); prev=ch
    calc=zlib.crc32(bytes(pt))&0xffffffff
    print("seq",seq,"stored",stored,"plaintext",bytes(pt),"crc",hex(calc),"expect",hex(crc),"match",calc==crc)
    out.append(bytes(pt))
msg=b''.join(out)
print("MSG bytes:",msg)
print("ASCII:",msg.decode('latin1'))
print("sha",hashlib.sha256(msg).hexdigest(),"target",tsha,"match",hashlib.sha256(msg).hexdigest()==tsha)
ans=msg.decode('latin1')
open('/home/thinh/ctf/bypassctf/scratch/21/seq17_deltalog_answer.txt','w').write(ans)
