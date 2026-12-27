import json, random, hashlib
d=json.load(open('scratch/archive/folio13.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['p']; shares=o['shares']; want=o['answer_sha256']
print('p',p,'shares',len(shares),'sha',want)
# map each row to x in 1..100 matching u and v
tab={}
for x in range(1,101):
    u=(x*x+17*x+9)%p; v=(x**3+3*x)%p
    tab[(u,v)]=x
rows=[]
for i,(u,v,w) in enumerate(shares):
    x=tab.get((u%p,v%p))
    if x is None:
        # try match either u or v
        cands_u=[xx for (uu,vv),xx in tab.items() if uu==u%p]
        cands_v=[xx for (uu,vv),xx in tab.items() if vv==v%p]
        print('row',i,'no exact match; u cands',cands_u,'v cands',cands_v)
    rows.append((i,x,w%p))
print('matched xs',sum(1 for _,x,_ in rows if x is not None),'of',len(rows))
# check duplicates x
from collections import Counter
print('x duplicate counts',[k for k,v in Counter(x for _,x,_ in rows if x is not None).items() if v>1][:10])
# robust fit deg11 to (x,w) where x known; allow some rows with unknown x? first assume all x known
known=[(x,w) for _,x,w in rows if x is not None]
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for col in range(n):
        pv=next((i for i in range(col,n) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(n):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def ev(coef,x,p):
    v=0
    for a in reversed(coef): v=(v*x+a)%p
    return v
random.seed(0)
found=None
for trial in range(50000):
    sub=random.sample(known,12)
    if len(set(x for x,_ in sub))<12: continue
    co=interp(sub,p)
    if co is None: continue
    good=[(x,w) for x,w in known if ev(co,x,p)==w]
    if len(good)==len(known)-9:
        print('trial',trial,'coef',co,'good',len(good),'bad',[ (x,w) for x,w in known if ev(co,x,p)!=w])
        found=co; break
if found:
    ans=','.join(map(str,found))
    print('ANSWER',ans)
    print('sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want,'match',hashlib.sha256(ans.encode()).hexdigest()==want)
    open('scratch/archive/rec13_0_answer.txt','w').write(ans)
