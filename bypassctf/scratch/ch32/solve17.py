import json, random, itertools
rec=json.load(open('scratch/ch32/page17.json'))
o=rec['observations']; p=o['p']; rows=o['rows']
def solfl(A,b,p):
    n=len(A); M=[A[i][:]+[b[i]%p] for i in range(n)]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def eq_rows(src,dst):
    x,y=src; u,v=dst
    # unknown h00,h01,h02,h10,h11,h12,h20,h21
    r1=[x,y,1,0,0,0,(-u*x)%p,(-u*y)%p]; b1=u%p
    r2=[0,0,0,x,y,1,(-v*x)%p,(-v*y)%p]; b2=v%p
    return [r1,r2],[b1,b2]
def apply(H,pt):
    x,y=pt
    w=(H[6]*x+H[7]*y+H[8])%p
    if w==0: return None
    inv=pow(w,-1,p)
    return ((H[0]*x+H[1]*y+H[2])%p*inv%p,(H[3]*x+H[4]*y+H[5])%p*inv%p)
def same_proj(a,b):
    if a is None or b is None: return False
    return a[0]==b[0] and a[1]==b[1]
random.seed(0)
for trial in range(10000):
    sub=random.sample(range(len(rows)),4)
    A=[]; b=[]
    for i in sub:
        srcr,dstr=rows[i]
        src=(srcr[0]*pow(srcr[2],-1,p)%p, srcr[1]*pow(srcr[2],-1,p)%p)
        dst=(dstr[0]*pow(dstr[2],-1,p)%p, dstr[1]*pow(dstr[2],-1,p)%p)
        er,eb=eq_rows(src,dst); A+=er; b+=eb
    sol=solfl(A,b,p)
    if sol is None: continue
    H=sol+[1]
    good=[i for i,(sr,dr) in enumerate(rows) if same_proj(apply(H,(sr[0]*pow(sr[2],-1,p)%p,sr[1]*pow(sr[2],-1,p)%p)),(dr[0]*pow(dr[2],-1,p)%p,dr[1]*pow(dr[2],-1,p)%p))]
    if len(good)==18:
        # det
        det=(H[0]*(H[4]*H[8]-H[5]*H[7])-H[1]*(H[3]*H[8]-H[5]*H[6])+H[2]*(H[3]*H[7]-H[4]*H[6]))%p
        print('trial',trial,'good',good,'det',det,'H',H)
        open('scratch/ch32/result17.txt','w').write(json.dumps(H,separators=(',',':')))
        break
else: print('not found')
