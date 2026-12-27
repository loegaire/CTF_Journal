import json, math
rec=json.load(open('scratch/ch32/page22.json'))
rows=rec['observations']['rows']
def dlog(g,h,p,q):
    m=math.isqrt(q)+1
    table={}
    e=1
    for j in range(m):
        table.setdefault(e,j); e=e*g%p
    factor=pow(pow(g,m,p),-1,p)
    cur=h
    for i in range(m+1):
        if cur in table:
            x=i*m+table[cur]
            if x<q and pow(g,x,p)==h: return x
        cur=cur*factor%p
    return None
mods=[]; rems=[]
for p,q,g,h in rows:
    x=dlog(g,h,p,q)
    print(p,q,g,h,'->',x, pow(g,x,p)==h if x is not None else None)
    assert x is not None and pow(g,x,p)==h
    mods.append(q); rems.append(x)
# CRT
N=0; M=1
for r,m in zip(rems,mods):
    t=((r-N)%m)*pow(M,-1,m)%m
    N+=M*t; M*=m
N%=M
print('M bits',M.bit_length(),'N',N)
print('verify',all(pow(g,N,p)==h for p,q,g,h in rows))
open('scratch/ch32/result22.txt','w').write(json.dumps(N))
