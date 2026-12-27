import json, collections, hashlib
o=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq20_observations.json'))
p=o['p']; probes=o['probes']; target=o['target']; tsha=o['answer_sha256']
print("p",p,"nprobes",len(probes),"target rows",len(target),"target row len",len(target[0]))
# gather all cell pairs
cells=[]
for inp,exp in probes:
    for x,y in zip(inp,exp): cells.append((x,y))
print("total cells",len(cells),"want",len(cells)-5)
best=None
for i in range(len(cells)):
    for j in range(i+1,len(cells)):
        x1,y1=cells[i]; x2,y2=cells[j]
        if (x2-x1)%p==0: continue
        a=(y2-y1)*pow((x2-x1)%p,-1,p)%p
        if a==0: continue
        b=(y1-a*x1)%p
        cnt=sum(1 for x,y in cells if (a*x+b)%p==y%p)
        if best is None or cnt>best[0]:
            best=(cnt,a,b)
            if cnt==len(cells)-5: break
    else: continue
    if best and best[0]==len(cells)-5: break
print("best",best)
cnt,a,b=best
assert cnt==len(cells)-5,(cnt,len(cells)-5)
print("affine a,b =",a,b)
# decode target
vals=[v for row in target for v in row]
inv_a=pow(a,-1,p)
plain=[(inv_a*(y-b))%p for y in vals]
print("plain ints:",plain)
print("as bytes:",bytes(plain))
# trim terminal zeros padding
s=bytes(plain)
print("with zeros:",repr(s))
# terminal zero cells are padding -> strip trailing zero(s)
st=s.rstrip(b'\x00')
print("stripped:",repr(st))
print("sha",hashlib.sha256(st).hexdigest(),"target",tsha,"match",hashlib.sha256(st).hexdigest()==tsha)
print("sha full",hashlib.sha256(s).hexdigest(),"match",hashlib.sha256(s).hexdigest()==tsha)
ans=st.decode('latin1')
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq20_composite_answer.txt','w').write(ans)
