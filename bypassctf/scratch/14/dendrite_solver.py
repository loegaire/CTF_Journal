import re, json
from collections import Counter, defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_032.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
leaves=j['leaves']; reps=j['replicates']
print("leaves",len(leaves),leaves,"reps",len(reps))
by=defaultdict(list)
for a,b,h in reps: by[tuple(sorted((a,b)))].append(h)
print("npairs",len(by),"counts per pair",Counter(len(v) for v in by.values()))
# majority and distribution
dist={}
diststats=Counter()
for k,v in by.items():
    c=Counter(v); mode,cnt=c.most_common(1)[0]
    diststats[(len(v),cnt)]+=1
    dist[k]=mode
print("diststats",diststats)
# check all mode count 5
bad=[(k,v) for k,v in by.items() if Counter(v).most_common(1)[0][1]!=5]
print("pairs with majority !=5:",len(bad),bad[:5])
# check ultrametric (triangle strong): d(x,z) <= max(d(x,y),d(y,z)) for all triples? sample check
import random
rng=random.Random(1)
viol=0
for _ in range(100000):
    x,y,z=rng.sample(leaves,3)
    d=dist
    if d[tuple(sorted((x,z)))] > max(d[tuple(sorted((x,y)))], d[tuple(sorted((y,z)))]): viol+=1
print("sampled ultrametric violations",viol)
# reconstruct tree
def D(a,b): return dist[tuple(sorted((a,b)))]
merges=[]
def build(S):
    if len(S)<=1: return
    h=max(D(S[i],S[jj]) for i in range(len(S)) for jj in range(i+1,len(S)))
    x=S[0]
    A=[y for y in S if y==x or D(x,y)<h]
    B=[y for y in S if y!=x and D(x,y)==h]
    # verify cross all == h, within < h
    ok=True
    for a in A:
        for b in B:
            if D(a,b)!=h: ok=False
    for a in A:
        if a!=x and D(x,a)>=h: ok=False
    if not ok:
        print("WARN partition not valid at h",h,"S",S,"A",A,"B",B)
    merges.append((h,sorted(S)))
    build(A); build(B)
build(leaves)
print("nmerges",len(merges),"heights distinct",len(set(h for h,_ in merges))==len(merges))
merges.sort(key=lambda z:z[0])
ans=';'.join(f"{h}:{','.join(cl)}" for h,cl in merges)
print("answer len",len(ans))
print(ans)
open('dendrite_answer.txt','w').write(ans)
