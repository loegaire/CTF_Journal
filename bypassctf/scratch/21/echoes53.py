import sys, json, zlib, hashlib, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq52_rollback_answer.txt').read().strip()+"\n"+open('seq52_scans_answer.txt').read().strip()
blocks=chain.get_seq(53,prev)
fd={n:d for n,d in blocks[0][1]}
card=json.loads(fd['directory-card.json'])
print("card:",card)
nblocks=card['blocks']; term=card['terminal_crc32']; arch=card['archive_sha256']
frags={n:d for n,d in fd.items() if n.startswith('fragments/')}
print("nfrags",len(frags))

def try_decode(d, rev):
    if len(d)<8: return None
    if rev=='A':
        par=d[0]; ordn=d[1]; plen=int.from_bytes(d[2:4],'little'); crc=int.from_bytes(d[4:8],'little')
    else:
        crc=int.from_bytes(d[0:4],'big'); ordn=d[4]; par=d[5]; plen=int.from_bytes(d[6:8],'big')
    body=d[8:]
    if plen!=len(body): return None
    key=(par ^ ((ordn*29)&255)) & 255
    dew=bytes(x^key for x in body)
    out=bytearray()
    for i in range(0,len(dew)-1,2):
        if rev=='A': cnt=dew[i]; val=dew[i+1]
        else: val=dew[i]; cnt=dew[i+1]
        if cnt==0: return None
        out+=bytes([val])*cnt
    if len(dew)%2: return None
    # xor-delta decode
    plain=bytearray(); prevb=0
    for x in out:
        p=x^prevb; plain.append(p); prevb=p
    if zlib.crc32(bytes(plain))&0xffffffff != crc: return None
    return dict(rev=rev,par=par,ordn=ordn,plen=plen,crc=crc,plain=bytes(plain))

cands=[]
for name,d in frags.items():
    for rev in ('A','B'):
        r=try_decode(d,rev)
        if r:
            r['frag']=name; cands.append(r)
print("valid candidate blocks:",len(cands))
print("by rev:",collections.Counter(c['rev'] for c in cands))
print("ordinal values:",collections.Counter(c['ordn'] for c in cands))
print("sample:")
for c in cands[:10]:
    print("  ",c['frag'],c['rev'],"par",c['par'],"ord",c['ordn'],"crc",c['crc'],"plen",c['plen'],"plain",c['plain'][:50])
# duplicates plaintexts?
pl=collections.Counter(c['plain'] for c in cands)
print("distinct plaintexts:",len(pl))
# chain search
bylow=collections.defaultdict(list)
for c in cands: bylow[(c['par'],c['ordn'])].append(c)
sols=[]
def dfs(pos, par_tag, prevcrc, path, used):
    if pos==nblocks:
        if path[-1]['crc']==term:
            cat=b''.join(x['plain'] for x in path)
            if hashlib.sha256(cat).hexdigest()==arch:
                sols.append(list(path))
        return
    ordn=pos%8
    for c in bylow.get((par_tag,ordn),[]):
        if c['frag'] in used: continue
        if pos==nblocks-1 and c['crc']!=term: continue
        used.add(c['frag']); path.append(c)
        dfs(pos+1, c['crc']&0xff, c['crc'], path, used)
        path.pop(); used.remove(c['frag'])
dfs(0, 0, None, [], set())
print("full-chain solutions:",len(sols))
for si,s in enumerate(sols[:3]):
    cat=b''.join(x['plain'] for x in s)
    print("sol",si,"len",len(cat),"sha",hashlib.sha256(cat).hexdigest()==arch)
    print("frags:",[x['frag'] for x in s])
    print("revs:",[x['rev'] for x in s])
    print("text:",cat[:200])
    open('seq53_echoes_answer.txt','wb').write(cat)
