import json, itertools
obs=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq2_observations.json'))
print("sha target",obs['answer_sha256'])
allroots=[]
for row in obs['rows']:
    p,S,P,a,b,Q,C=row
    inva=pow(a,-1,p)
    sumv2=((Q - b*S)*inva)%p
    # e1=S, e2=(S^2 - sumv2)/2, e3=P
    e1=S%p
    e2=((S*S - sumv2)*pow(2,-1,p))%p
    e3=P%p
    # roots of x^3 - e1 x^2 + e2 x - e3
    roots=[v for v in range(p) if (v*v*v - e1*v*v + e2*v - e3)%p==0]
    # check multiplicity via derivative; and check cubic tag for k=3
    # p3 from Newton: p3=e1*p2 - e2*p1 + 3*e3
    sumv3=(e1*sumv2 - e2*e1 + 3*e3)%p
    cubic_expect=(sumv3 + 3*e1 + 5*3)%p
    # also check cubic tag if k = number of roots
    print(f"p={p} S={S} P={P} sumv2={sumv2} e2={e2} roots={roots} nroots={len(roots)} cubic_tag_calc(k=3)={cubic_expect} actual C={C} match={cubic_expect==C}")
    allroots.append((p,roots))
