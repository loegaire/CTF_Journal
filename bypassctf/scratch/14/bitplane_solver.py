import re, json, base64, struct, hashlib, itertools
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_023.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
card=None; planes_b64={}
for it in js:
    if it['name']=='card.json': card=it['json']
    elif it['name'].startswith('planes/'): planes_b64[it['name']]=base64.b64decode(it['base64'])
print("card keys/items", {k:(v if not isinstance(v,list) else f'list len {len(v)}') for k,v in card.items()})
samples=card['samples']
print("n samples",len(samples),"first5",samples[:5])

def decode_rle(data):
    bits=[]; i=0; recs=0
    while i < len(data):
        if i+5>len(data): print("trailing",len(data)-i); break
        bit=data[i]; cnt=struct.unpack('<I',data[i+1:i+5])[0]; i+=5; recs+=1
        if bit not in (0,1): print("bad bit",bit)
        bits.extend([bit]*cnt)
    return bits,recs
planes={}
for name in sorted(planes_b64):
    idx=int(re.search(r'(\d+)\.rle',name).group(1))
    bits,recs=decode_rle(planes_b64[name])
    planes[idx]=bits
    print(name,"bytes",len(planes_b64[name]),"records",recs,"total bits",len(bits),"ones",sum(bits))
print("plane lengths", {k:len(v) for k,v in planes.items()})
L=len(planes[0])
print("all equal?", all(len(v)==L for v in planes.values()), "L",L, "L%8",L%8)
# calibration consensus
def permute_bits(src,perm):
    # output bit j = input bit perm[j]
    out=0
    for j in range(8):
        out |= ((src>>perm[j])&1)<<j
    return out
best=[]
for perm in itertools.permutations(range(8)):
    masks=[exp ^ permute_bits(src,perm) for src,exp in samples]
    mode,cnt=Counter(masks).most_common(1)[0]
    best.append((cnt,perm,mode))
best.sort(key=lambda z:-z[0])
print("top calibration candidates:")
for cnt,perm,mode in best[:10]:
    print(" cnt",cnt,"perm",perm,"mask",mode)
cnt,perm,mask=best[0]
if len(best)>1 and best[1][0]==cnt: print("TIE at top", best[:5])
print("chosen perm",perm,"mask",mask,"consensus",cnt,"/",len(samples))
# errors
errs=[i for i,(src,exp) in enumerate(samples) if (permute_bits(src,perm)^mask)!=exp]
print("errors",len(errs),errs)
# reconstruct exported bytes from planes, try conventions
def build(convention):
    # convention 'lsb': plane j is bit j; 'msb': plane 0 is bit7
    out=bytearray()
    for i in range(L):
        b=0
        for j in range(8):
            bit=planes[j][i]
            if convention=='lsb': b |= bit<<j
            else: b |= bit<<(7-j)
        out.append(b)
    return bytes(out)
def invert(expbytes):
    res=bytearray()
    for e in expbytes:
        p=e ^ mask
        s=0
        for j in range(8):
            s |= ((p>>j)&1)<<perm[j]
        res.append(s)
    return bytes(res)
sha=card['archive_sha256']; size=card['size']
for conv in ('lsb','msb'):
    exp=build(conv); src=invert(exp)
    print("conv",conv,"exp first16",exp[:16].hex(),"src first16",src[:16].hex())
    for nm,st in [('rstrip',src.rstrip(b'\x00')),('truncsize',src[:size]),('full',src)]:
        h=hashlib.sha256(st).hexdigest()
        print("   ",nm,"len",len(st),"sha match",h==sha)
        if h==sha:
            chunk=st[256:304]
            print("   CHUNK",chunk, chunk.decode('ascii',errors='replace'))
