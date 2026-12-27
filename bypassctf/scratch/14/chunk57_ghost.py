import re,json,itertools,random,numpy as np
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_057.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
j=obj[0]['json']; rows=j['rows']; bound=j['bound']; corrupt=j['corrupt_rows']; nf=j['features']
print("features",nf,"bound",bound,"corrupt",corrupt,"rows",len(rows),"good",len(rows)-corrupt)
X=np.array([r['features'] for r in rows],dtype=float)
y=np.array([r['output'] for r in rows],dtype=float)
ids=[r['id'] for r in rows]
rng=random.Random(12345)
found={}
for p,q in itertools.combinations(range(nf),2):
    # design columns: 1, x0..x5, x_p*x_q
    A=np.column_stack([np.ones(len(rows))]+[X[:,i] for i in range(nf)]+[X[:,p]*X[:,q]])
    best=None
    tries=0
    while tries<5000:
        tries+=1
        idx=rng.sample(range(len(rows)),8)
        As=A[idx]
        if abs(np.linalg.det(As))<1e-9: continue
        try: sol=np.linalg.solve(As,y[idx])
        except np.linalg.LinAlgError: continue
        r=np.rint(sol)
        if np.max(np.abs(sol-r))>1e-5: continue
        coef=r.astype(int)
        if np.any(np.abs(coef)>bound): continue
        if coef[-1]==0: continue
        # exact match count
        pred=A@coef
        m=pred==y
        cnt=int(m.sum())
        if cnt>=30:
            # record
            key=tuple(coef.tolist())
            found[(p,q,key)]=(cnt,tries)
            print("FOUND pair",p,q,"coef",coef.tolist(),"matches",cnt,"tries",tries,flush=True)
            if cnt==len(rows)-corrupt:
                break
    # if not found maybe continue; all pairs
print("total candidate models",len(found))
for (p,q,key),(cnt,tr) in found.items():
    print("model pair",p,q,"coef",key,"matches",cnt)
# pick model with exactly 30 matches and unique
cands=[(k,v) for k,v in found.items() if v[0]==len(rows)-corrupt]
print("exact-good candidates",len(cands))
if len(cands)==0:
    # try tolerance maybe coefficients bound inclusive? print max matches
    raise SystemExit
(p,q,key),(cnt,tr)=cands[0]
coef=np.array(key)
A=np.column_stack([np.ones(len(rows))]+[X[:,i] for i in range(nf)]+[X[:,p]*X[:,q]])
pred=A@coef
bad=[ids[i] for i in range(len(rows)) if pred[i]!=y[i]]
print("bad",len(bad),bad)
b=key[0]; lin=list(key[1:1+nf]); c=key[-1]
ans=f"{p},{q}|"+",".join(map(str,[b]+lin+[c]))+"|"+",".join(sorted(bad))
print("ANS",ans)
open('interaction57_answer.txt','w').write(ans)
