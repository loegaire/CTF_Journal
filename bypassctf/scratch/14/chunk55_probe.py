import re,json,base64,hashlib,struct
from collections import Counter
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_055.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
card=obj[0]['json']; samples=card['samples']
print("card",{k:v for k,v in card.items() if k!='samples'},"nsamples",len(samples))
# infer for each output bit i: (input bit j, maskbit)
rules=[]
for i in range(8):
    votes=Counter()
    for s,e in samples:
        eb=(e>>i)&1
        for j in range(8):
            sb=(s>>j)&1
            mb=eb^sb
            votes[(j,mb)]+=1
    top=votes.most_common(5)
    print("outbit",i,"top",top)
    rules.append(top[0][0])
print("perm",rules,"distinct",len(set(r[0] for r in rules)))
# parse planes
planes=[]
for i in range(8):
    e=obj[1+i]
    raw=base64.b64decode(e['base64'])
    print("plane",i,e['name'],"rawlen",len(raw),"mod5",len(raw)%5)
    bits=[]
    pos=0
    while pos+5<=len(raw):
        bit=raw[pos]; cnt=struct.unpack('<I',raw[pos+1:pos+5])[0]
        assert bit in (0,1),(bit,pos)
        bits.extend([bit]*cnt)
        pos+=5
    print("  bits len",len(bits),"ones",sum(bits))
    planes.append(bits)
print("plane lengths",[len(p) for p in planes])
# infer masks from calibration
perm=[r[0] for r in rules]
masks=[]
for i in range(8):
    votes=Counter()
    for s,e in samples:
        eb=(e>>i)&1; sb=(s>>perm[i])&1
        votes[eb^sb]+=1
    masks.append(votes.most_common(1)[0][0])
    print("outbit",i,"mask votes",votes.most_common(3))
# find good samples
good=[]; bad=[]
for idx,(s,e) in enumerate(samples):
    ok=True
    for i in range(8):
        eb=(e>>i)&1; sb=(s>>perm[i])&1
        if (sb^masks[i])!=eb: ok=False
    (good if ok else bad).append(idx)
print("good samples",len(good),"bad",bad)
# reconstruct exported bytes from planes length L
L=len(planes[0]); assert all(len(p)==L for p in planes)
E=bytearray(L)
for k in range(L):
    b=0
    for i in range(8):
        b |= planes[i][k]<<i
    E[k]=b
# undo permutation/polarity: source bit perm[i] = outbit i XOR mask[i]
S=bytearray(L)
for k in range(L):
    out=E[k]; src=0
    for i in range(8):
        b=((out>>i)&1)^masks[i]
        src |= b<<perm[i]
    S[k]=src
print("reconstructed L",L,"size",card['size'],"sha",hashlib.sha256(bytes(S[:card['size']])).hexdigest(),"match",hashlib.sha256(bytes(S[:card['size']])).hexdigest()==card['archive_sha256'])
print("offset256 48",repr(bytes(S[256:256+48])))
# try alternate plane bit indexing if fail: plane i -> output bit 7-i etc handled in script below
# ---- article1 inspect ----
obj1=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
print("art1 entries",len(obj1))
for e in obj1:
    j=e['json']; print("entry",e.get('name'),"keys",list(j.keys()))
    for k,v in j.items():
        if isinstance(v,list): print("  ",k,"len",len(v),"sample",str(v[:2])[:300])
        else: print("  ",k,v)
