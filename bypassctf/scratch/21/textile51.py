import sys, json, zlib, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq50_carrier_answer.txt').read().strip()+"\n"+open('seq50_exponent_answer.txt').read().strip()
blocks=chain.get_seq(51,prev)
fd={n:d for n,d in blocks[0][1]}
cal=json.loads(fd['codec-calibration.json'])
pc=cal['possible_characters']; wit=cal['witnesses']
table=[None]*len(pc)
for w in wit:
    idx=w['index']; obs=w['observations']
    cnt=collections.Counter(obs)
    val,n=cnt.most_common(1)[0]
    table[idx]=val
print("table:",bytes(table))
print("is permutation of printable:",sorted(table)==pc)
table=list(table)

def mtf_decode(stream, table):
    tab=list(table); out=[]
    i=0
    while i+1<len(stream):
        count=stream[i]; idx=stream[i+1]; i+=2
        if count==0: return None
        for _ in range(count):
            if idx>=len(tab): return None
            c=tab.pop(idx); out.append(c); tab.insert(0,c)
    return out

def inv_bwt(L, p):
    n=len(L)
    # LF mapping
    C={}
    for ch in set(L): C[ch]=sorted(L).index(ch) if False else None
    from collections import Counter
    cnt=Counter(L)
    alph=sorted(cnt)
    start={}; s=0
    for ch in alph: start[ch]=s; s+=cnt[ch]
    occ={ch:0 for ch in alph}
    LF=[0]*n
    for i,ch in enumerate(L):
        LF[i]=start[ch]+occ[ch]; occ[ch]+=1
    out=[]; i=p
    for _ in range(n):
        out.append(L[i]); i=LF[i]
    return bytes(reversed(out))

files={n:d for n,d in fd.items() if n.startswith('weaves/')}
res=[]
for name in sorted(files):
    d=files[name]
    crc=int.from_bytes(d[:4],'big'); size=int.from_bytes(d[4:6],'big'); par=d[6]
    body=d[7:]
    L=mtf_decode(body, table)
    ok=None
    if L is None or len(L)!=size:
        res.append((name,'badstream',len(L) if L else None,size,crc,par)); continue
    found=[]
    for p in range(len(L)):
        s=inv_bwt(L,p)
        if zlib.crc32(s)&0xffffffff==crc:
            found.append((p,s))
    if len(found)==1:
        p,s=found[0]
        res.append((name,'OK',p,s[:2],s[2:3],len(s),crc,par,s))
    else:
        res.append((name,'nfound%d'%len(found),crc,par,bytes(L[:20])))
for r in res[:20]:
    print(r[:8], r[8] if len(r)>8 else '')
print("summary:",collections.Counter(r[1] for r in res))
