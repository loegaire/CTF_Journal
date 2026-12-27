import json, math
rec=json.load(open('scratch/ch32/page07.json'))
p=rec['observations']['p']; g=rec['observations']['g']; ws=rec['observations']['witnesses']
n=p-1
m=math.isqrt(n)+1
# baby steps g^j
table={}
e=1
for j in range(m):
    if e not in table: table[e]=j
    e=e*g%p
factor=pow(pow(g,m,p),-1,p)
res=[]
for w in ws:
    cur=w; ans=None
    for i in range(m+1):
        if cur in table:
            ans=i*m+table[cur]
            if pow(g,ans,p)==w: break
        cur=cur*factor%p
    print(w,ans,pow(g,ans,p)==w if ans is not None else None)
    res.append(ans)
open('scratch/ch32/result07.txt','w').write(json.dumps(res,separators=(',',':')))
