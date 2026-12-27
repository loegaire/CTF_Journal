import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools, hashlib, math
from fractions import Fraction
from collections import defaultdict, Counter
from chainlib import parse_record
plain=open('chunk9_plain.bin','rb').read()
title,arts=parse_record(9,plain)
j0=arts[0]['obs'][0]['json']
tp=j0['tie_points']; targets=j0['targets']; target_sha=j0['answer_sha256']
bych=defaultdict(list)
for ch,u,v in tp: bych[ch].append((u,v))

def det3(M):
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])
           -M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
           +M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))

def solve3(rows):
    # rows: 3x3 fractions A, b vector
    A=[[Fraction(x) for x in r] for r in rows]
    D=det3(A)
    if D==0: return None
    sol=[]
    for col in range(3):
        M=[row[:] for row in A]
        for i in range(3): M[i][col]=Fraction(1)
        # Cramer with b = (1,1,1) since rows are [u^2,u,1] and we solve A*[a,b,c] = [v1,v2,v3]
        sol.append(None)
    return D

def fit_quad(p1,p2,p3):
    (u1,v1),(u2,v2),(u3,v3)=p1,p2,p3
    A=[[Fraction(u1*u1),Fraction(u1),Fraction(1)],
       [Fraction(u2*u2),Fraction(u2),Fraction(1)],
       [Fraction(u3*u3),Fraction(u3),Fraction(1)]]
    b=[Fraction(v1),Fraction(v2),Fraction(v3)]
    D=det3(A)
    if D==0: return None
    res=[]
    for col in range(3):
        M=[row[:] for row in A]
        for i in range(3): M[i][col]=b[i]
        res.append(det3(M)/D)
    return res

best={}
for ch,pts in bych.items():
    cands=Counter()
    for trip in itertools.combinations(range(len(pts)),3):
        q=fit_quad(pts[trip[0]],pts[trip[1]],pts[trip[2]])
        if q is None: continue
        if all(x.denominator==1 for x in q):
            a,b,c=[int(x) for x in q]
            if a<=0: continue
            cnt=sum(1 for u,v in pts if a*u*u+b*u+c==v)
            cands[(a,b,c,cnt)]+=1
    top=cands.most_common(5)
    print("channel",ch,"best:",top[:3])
    if top:
        a,b,c,cnt=top[0][0]
        best[ch]=(a,b,c,cnt)
# solve targets
answers=[]
for ch,local in targets:
    a,b,c,cnt=best[ch]
    # solve a u^2 + b u + (c-local)=0
    D=b*b - 4*a*(c-local)
    if D<0: print("no real root",ch,local); continue
    s=math.isqrt(D)
    if s*s!=D: print("non-square disc",ch,local,D); continue
    roots=set()
    for num in (-b+s, -b-s):
        if num%(2*a)==0:
            u=num//(2*a)
            if 0<=u<100000: roots.add(u)
    print("target",ch,local,"-> roots",roots,"quad",(a,b,c))
    if len(roots)!=1: print("  WARNING roots count",len(roots))
    answers.append(min(roots))
ans=",".join(map(str,answers))
print("ANSWER:",ans)
print("sha match:", hashlib.sha256(ans.encode()).hexdigest()==target_sha)
if hashlib.sha256(ans.encode()).hexdigest()==target_sha:
    open('p16_clocks_ans.txt','w').write(ans)
