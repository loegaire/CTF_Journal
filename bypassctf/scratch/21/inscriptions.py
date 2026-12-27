import json, zlib
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq8_inscriptions.json'))
alphabet=d['alphabet']; L=d['original_length']; recs=d['records']
def editdist(a,b):
    n=len(a); m=len(b)
    prev=list(range(m+1))
    for i in range(1,n+1):
        cur=[i]+[0]*m
        ca=a[i-1]
        for j in range(1,m+1):
            cur[j]=min(prev[j]+1, cur[j-1]+1, prev[j-1]+(0 if ca==b[j-1] else 1))
        prev=cur
    return prev[m]
def find_original(rec):
    copies=rec['copies']; target=rec['crc32']
    c24=next(c for c in copies if len(c)==24)
    hits=[]
    for dp in range(24):
        base=c24[:dp]+c24[dp+1:]
        # try no substitution
        if zlib.crc32(base.encode())&0xffffffff==target: hits.append(base)
        for sp in range(L):
            for ch in alphabet:
                if ch==base[sp]: continue
                cand=base[:sp]+ch+base[sp+1:]
                if zlib.crc32(cand.encode())&0xffffffff==target:
                    hits.append(cand)
    # also try from a length-22 copy: insert 1 char then substitute 0/1
    if not hits:
        c22=next(c for c in copies if len(c)==22)
        cands=set()
        for ip in range(23):
            for ch in alphabet:
                cand=c22[:ip]+ch+c22[ip:]
                cands.add(cand)
        for base in list(cands):
            if zlib.crc32(base.encode())&0xffffffff==target: hits.append(base)
            for sp in range(L):
                for ch in alphabet:
                    if ch==base[sp]: continue
                    cand=base[:sp]+ch+base[sp+1:]
                    if zlib.crc32(cand.encode())&0xffffffff==target: hits.append(cand)
    # verify against all copies
    good=[]
    for h in set(hits):
        ds=[editdist(h,c) for c in copies]
        if all(x<=2 for x in ds):
            good.append((h,ds))
    return good

allans=[]
for rec in sorted(recs,key=lambda r:r['index']):
    good=find_original(rec)
    print("index",rec['index'],"hits",len(good))
    for h,ds in good[:5]:
        print("   ",h,"dists",ds)
    if good:
        allans.append(good[0][0])
    else:
        allans.append(None)
print("allans none?",[i for i,x in enumerate(allans) if x is None])
ans=''.join(x for x in allans if x)
print("ANSWER len",len(ans))
print(ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq8_inscription_answer.txt','w').write(ans)
