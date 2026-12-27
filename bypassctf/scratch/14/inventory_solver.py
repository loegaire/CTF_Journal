import re, json, itertools

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_027.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
items=j['items']; TM=j['total_mass']; TF=j['total_flux']; CC=tuple(j['class_counts'])
n=len(items); h=n//2
print("n",n,"split",h,"targets",TM,TF,CC)

def enumerate_half(idxs):
    # returns list of (mass,flux,counts_tuple,bitmask)
    out=[]
    m=len(idxs)
    # prune if count exceeds target
    def rec(k,mass,flux,cnts,mask):
        if mass>TM or flux>TF: return
        if k==m:
            out.append((mass,flux,cnts,mask)); return
        # skip
        rec(k+1,mass,flux,cnts,mask)
        # take
        it=items[idxs[k]]; cl=it['class']
        if cnts[cl]<CC[cl]:
            nc=list(cnts); nc[cl]+=1
            rec(k+1,mass+it['mass'],flux+it['flux'],tuple(nc),mask|(1<<k))
    rec(0,0,0,(0,0,0,0,0),0)
    return out

A=enumerate_half(list(range(h)))
B=enumerate_half(list(range(h,n)))
print("half subset counts",len(A),len(B))
from collections import defaultdict
mp=defaultdict(list)
for mass,flux,cnts,mask in A:
    mp[(mass,flux,cnts)].append(mask)
sols=[]
for mass,flux,cnts,mask in B:
    need=(TM-mass,TF-flux,tuple(CC[i]-cnts[i] for i in range(5)))
    if any(v<0 for v in need[2]): continue
    for ma in mp.get(need,[]):
        sols.append((ma,mask))
print("solutions",len(sols))
if sols:
    seen=set()
    for ma,mb in sols:
        sel=[i for i in range(h) if ma>>i&1]+[h+i for i in range(n-h) if mb>>i&1]
        ids=sorted(items[i]['id'] for i in sel)
        key=tuple(ids)
        if key in seen: continue
        seen.add(key)
        print("sel n",len(sel),"ids",','.join(ids))
        # verify totals
        sm=sum(items[i]['mass'] for i in sel); sf=sum(items[i]['flux'] for i in sel)
        cnt=[0]*5
        for i in sel: cnt[items[i]['class']]+=1
        print(" verify mass",sm==TM,"flux",sf==TF,"counts",tuple(cnt)==CC)
    if len(seen)==1:
        ansnext=next(iter(seen))
        ans=','.join(ansnext)
        print("ANSWER",ans)
        open('inventory_answer.txt','w').write(ans)
