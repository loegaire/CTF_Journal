import re, json, zlib

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_043.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
alpha=j['alphabet']; L=j['original_length']; recs=j['records']
print("alpha",len(alpha),"L",L,"nrecs",len(recs))
def lev(a,b):
    n=len(a); m=len(b)
    prev=list(range(m+1))
    for i in range(1,n+1):
        cur=[i]+[0]*m
        ai=a[i-1]
        for k in range(1,m+1):
            cur[k]=min(prev[k]+1, cur[k-1]+1, prev[k-1]+(0 if ai==b[k-1] else 1))
        prev=cur
    return prev[m]
originals={}
for rec in recs:
    idx=rec['index']; copies=rec['copies']; target=rec['crc32']
    # choose a len24 copy
    ref=next((c for c in copies if len(c)==L+1), None)
    if ref is None:
        print("no len+1 copy for",idx); continue
    hits=[]
    seen=set()
    for d in range(len(ref)):
        temp=ref[:d]+ref[d+1:]
        for p in range(L):
            base=temp[p]
            for ch in alpha:
                cand=temp[:p]+ch+temp[p+1:]
                if cand in seen: continue
                seen.add(cand)
                if zlib.crc32(cand.encode('ascii'))&0xffffffff==target:
                    hits.append(cand)
    print("index",idx,"candidates generated",len(seen),"crc hits",len(hits),hits[:5])
    good=[]
    for cand in hits:
        dists=[lev(cand,c) for c in copies]
        if max(dists)<=2:
            good.append((cand,dists))
    print("  good within edit distance 2:",len(good), good[:2])
    if good:
        originals[idx]=good[0][0]
    else:
        print("  NO GOOD CANDIDATE for index",idx)
print("originals found",len(originals),"of",len(recs))
if len(originals)==len(recs):
    ans=''.join(originals[i] for i in sorted(originals))
    print("ANSWER",ans,"len",len(ans))
    open('scarred_answer.txt','w').write(ans)
else:
    print("missing indices",sorted(set(r['index'] for r in recs)-set(originals)))
