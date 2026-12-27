import json, hashlib, itertools
from fractions import Fraction

j=json.load(open('rec15_art0_0_observations.json'))
rays=j['rays']
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])

def point_on_ray_forward(P, s, d):
    # P rational tuple; want P = s + t d, t>0, t real
    # solve using components where d != 0; t = (P-s)/d
    t=None
    for k in range(3):
        if d[k]!=0:
            tk=(P[k]-s[k])/d[k]
            if t is None: t=tk
            elif tk!=t: return False
        else:
            if P[k]!=s[k]: return False
    return t is not None and t>0

cand={}
for i,k in itertools.combinations(range(len(rays)),2):
    _,s1,d1=rays[i]; _,s2,d2=rays[k]
    d1=tuple(d1); d2=tuple(d2); s1=tuple(s1); s2=tuple(s2)
    n=cross(d1,d2)
    if n==(0,0,0): continue
    w=sub(s2,s1)
    if dot(w,n)!=0: continue
    nn=dot(n,n)
    tn=dot(cross(w,d2),n)
    un=dot(cross(w,d1),n)
    if tn<=0 or un<=0: continue
    t=Fraction(tn,nn)
    P=tuple(Fraction(s1[k])+t*d1[k] for k in range(3))
    cand[P]=cand.get(P,0)+1

print("distinct candidate intersection points:",len(cand))
# count rays through each candidate point
results=[]
for P in cand:
    ids=[]
    for idx,(rid,s,d) in enumerate(rays):
        if point_on_ray_forward(P, tuple(s), tuple(d)):
            ids.append(rid)
    results.append((len(ids), P, ids))
results.sort(key=lambda x:-x[0])
seen=set()
for cnt,P,ids in results[:10]:
    print("count",cnt,"P",P,"ids",sorted(ids)[:25])
for cnt,P,ids in results:
    if cnt>=14:
        print("\nPOINT",P,"count",cnt,"integer?",all(x.denominator==1 for x in P))
        print("ids",sorted(ids))
true=None
for cnt,P,ids in results:
    if cnt==18: true=(P,ids)
if true is None:
    print("No 18-ray point found!")
else:
    P,ids=true
    allids=sorted(r[0] for r in rays)
    nontrue=sorted(set(allids)-set(ids))
    print("true point:",P,"n rays",len(ids))
    # coordinates
    if all(x.denominator==1 for x in P): coord=",".join(str(x.numerator) for x in P)
    else: coord=",".join(str(x) for x in P)
    ans=coord+"|"+",".join(nontrue)
    print("ANSWER:",ans)
    print("sha256",hashlib.sha256(ans.encode()).hexdigest())
    print("target",j['answer_sha256'])
    print("MATCH",hashlib.sha256(ans.encode()).hexdigest()==j['answer_sha256'])
    if hashlib.sha256(ans.encode()).hexdigest()==j['answer_sha256']:
        open('p31_los_ans.txt','w').write(ans)
