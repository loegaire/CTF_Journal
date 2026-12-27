import json, itertools, collections, math, hashlib
from fractions import Fraction
o=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq18_observations.json'))
tp=o['tie_points']; tg=o['targets']; tsha=o['answer_sha256']
bych=collections.defaultdict(list)
for c,u,l in tp: bych[c].append((u,l))
def solve3(pts):
    (u1,l1),(u2,l2),(u3,l3)=pts
    M=[[Fraction(u1*u1),Fraction(u1),Fraction(1),Fraction(l1)],
       [Fraction(u2*u2),Fraction(u2),Fraction(1),Fraction(l2)],
       [Fraction(u3*u3),Fraction(u3),Fraction(1),Fraction(l3)]]
    # gaussian
    for col in range(3):
        sel=None
        for i in range(col,3):
            if M[i][col]!=0: sel=i; break
        if sel is None: return None
        M[col],M[sel]=M[sel],M[col]
        inv=M[col][col]; M[col]=[v/inv for v in M[col]]
        for i in range(3):
            if i!=col and M[i][col]!=0:
                f=M[i][col]; M[i]=[M[i][j]-f*M[col][j] for j in range(4)]
    return [M[i][3] for i in range(3)]
models={}
for ch,pts in bych.items():
    best=None
    for comb in itertools.combinations(pts,3):
        sol=solve3(list(comb))
        if sol is None: continue
        if not all(x.denominator==1 for x in sol): continue
        a,b,c=int(sol[0]),int(sol[1]),int(sol[2])
        if a<=0: continue
        matches=sum(1 for u,l in pts if a*u*u+b*u+c==l)
        if best is None or matches>best[0]: best=(matches,a,b,c)
    models[ch]=best
    print("channel",ch,"best matches",best[0],"of",len(pts),"a,b,c",best[1:])
# solve targets
ans=[]
for ch,L in tg:
    matches,a,b,c=models[ch]
    # solve a*u^2+b*u+c=L, u>=0 integer
    D=b*b-4*a*(c-L)
    if D<0: print("neg disc",ch); continue
    s=math.isqrt(D)
    if s*s!=D: print("non-square disc",ch,D); continue
    roots=[]
    for num in (-b+s, -b-s):
        if num%(2*a)==0:
            u=num//(2*a)
            if 0<=u<100000: roots.append(u)
    print("channel",ch,"target",L,"roots",roots)
    assert len(roots)==1,(ch,roots)
    ans.append(roots[0])
s=','.join(map(str,ans))
print("ANSWER:",s)
print("sha",hashlib.sha256(s.encode()).hexdigest(),"target",tsha,"match",hashlib.sha256(s.encode()).hexdigest()==tsha)
open('/home/thinh/ctf/bypassctf/scratch/21/seq18_clocks_answer.txt','w').write(s)
