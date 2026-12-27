import re, json, base64, struct, zlib, hashlib
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_018.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
card=[it for it in js if it.get('name')=='directory-card.json'][0]['json']
frags={it['name']:base64.b64decode(it['base64']) for it in js if it.get('name','').startswith('fragments/')}
print("card", card, "nfrags", len(frags))

def decode_delta(expanded):
    out=bytearray(); prev=0
    for d in expanded:
        b=d^prev; out.append(b); prev=b
    return bytes(out)

def candidates(name,data):
    res=[]
    if len(data)<8: return res
    for rev in ('A','B'):
        if rev=='A':
            parent,ordinal,plen,crc = data[0],data[1],struct.unpack('<H',data[2:4])[0],struct.unpack('<I',data[4:8])[0]
        else:
            crc,ordinal,parent,plen = struct.unpack('>I',data[0:4])[0],data[4],data[5],struct.unpack('>H',data[6:8])[0]
        if plen != len(data)-8: continue
        key=(parent ^ (ordinal*29)) & 255
        w=bytes(b^key for b in data[8:])
        if len(w)%2: continue
        expanded=bytearray(); ok=True
        for i in range(0,len(w),2):
            if rev=='A':
                cnt,val=w[i],w[i+1]
            else:
                val,cnt=w[i],w[i+1]
            if cnt==0: ok=False; break
            expanded += bytes([val])*cnt
        if not ok: continue
        plain=decode_delta(expanded)
        if (zlib.crc32(plain)&0xffffffff)==crc:
            res.append(dict(name=name,rev=rev,parent=parent,ordinal=ordinal,plen=plen,crc=crc,plain=plain))
    return res

allc=[]
for name,data in sorted(frags.items()):
    cs=candidates(name,data)
    allc.extend(cs)
print("total valid candidates",len(allc))
# stats
by_ord=defaultdict(list); by_parent=defaultdict(list)
for c in allc:
    by_ord[c['ordinal']].append(c); by_parent[c['parent']].append(c)
print("ordinals", {k:len(v) for k,v in sorted(by_ord.items())})
print("parents count", len(by_parent))
# show candidates summary
for c in allc[:10]:
    print(c['name'], c['rev'], 'par',c['parent'],'ord',c['ordinal'],'crc',c['crc'],'low',c['crc']&255,'len',len(c['plain']), c['plain'][:40])

# chain search: first block parent 0, ordinal = pos%8? try both 1-based and 0-based
def search(base):
    # build by (parent, ordinal)
    idx=defaultdict(list)
    for c in allc: idx[(c['parent'],c['ordinal'])].append(c)
    # DFS depth 29
    results=[]
    def dfs(pos, parent, chain, used):
        if pos==card['blocks']:
            results.append(chain[:]); return
        wanted_ord=(pos+base)%8
        for c in idx.get((parent,wanted_ord),[]):
            if c['name'] in used: continue
            # avoid same fragment reuse
            used.add(c['name'])
            chain.append(c)
            dfs(pos+1, c['crc']&255, chain, used)
            chain.pop(); used.discard(c['name'])
    dfs(0,0,[],set())
    return results

for base in (0,1):
    res=search(base)
    print("base",base,"chains",len(res))
    finals=[]
    for ch in res:
        concat=b''.join(c['plain'] for c in ch)
        h=hashlib.sha256(concat).hexdigest()
        termok=(ch[-1]['crc']==card['terminal_crc32'])
        shaok=(h==card['archive_sha256'])
        if termok or shaok:
            finals.append((termok,shaok,ch,h,concat))
    print(" base",base,"terminal or sha match count",len(finals))
    for termok,shaok,ch,h,concat in finals[:5]:
        print("  termok",termok,"shaok",shaok,"sha",h[:16],"len",len(concat))
        print("  chain:", [(c['name'].split('/')[-1],c['rev'],c['parent'],c['ordinal']) for c in ch[:6]],"...")
