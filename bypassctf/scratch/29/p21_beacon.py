import json, itertools
from fractions import Fraction
from collections import Counter

obs0=json.load(open('rec11_art0_obs0.json'))
trj=json.load(open('p20_transforms.json'))
tr={f:{'S':v['S'],'p':tuple(v['p']),'sg':tuple(v['sg']),'T':tuple(v['T'])} for f,v in trj.items()}
def applyP(p,sg,v): return [sg[i]*v[p[i]] for i in range(3)]
def to_global(f,v):
    t=tr[f]; return tuple(t['S']*x+y for x,y in zip(applyP(t['p'],t['sg'],v),t['T']))
lo,hi=obs0['bounds']
sts=[]
for s in obs0['stations']:
    g=to_global(s['frame'],s['local'])
    sts.append({'id':s['id'],'g':g,'r':s['squared_range'],'norm':sum(x*x for x in g)})
N=len(sts)
def count_fit(B):
    return sum(1 for s in sts if sum((s['g'][k]-B[k])**2 for k in range(3))==s['r'])

def solve3(A,b):
    # A is 3x3 ints, b 3 ints; Cramer with Fractions
    def det(M):
        return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])
               -M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
               +M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
    D=det(A)
    if D==0: return None
    out=[]
    for col in range(3):
        M=[row[:] for row in A]
        for i in range(3): M[i][col]=b[i]
        out.append(Fraction(det(M),D))
    return out

found={}
triples=itertools.combinations(range(N),3)
for i,j,k in triples:
    si,sj,sk=sts[i],sts[j],sts[k]
    A=[[2*(sj['g'][t]-si['g'][t]) for t in range(3)],
       [2*(sk['g'][t]-si['g'][t]) for t in range(3)]]
    # need 3 eqs; use i vs j, i vs k, and? 3 unknowns Bx,By,Bz: subtract eqs gives 2 equations only.
    pass
# Better: unknowns B (3) with 4 stations: 3 difference equations.
found=Counter(); best=[]
for comb in itertools.combinations(range(N),4):
    i=comb[0]; base=sts[i]
    A=[]; b=[]
    for j in comb[1:]:
        sj=sts[j]
        # 2*(gj-gi).B = (ri-|gi|^2) - (rj-|gj|^2)
        A.append([2*(sj['g'][t]-base['g'][t]) for t in range(3)])
        b.append((base['r']-base['norm']) - (sj['r']-sj['norm']))
    B=solve3(A,b)
    if B is None: continue
    if any(x.denominator!=1 for x in B): continue
    Bi=tuple(int(x) for x in B)
    if not all(lo<=x<=hi for x in Bi): continue
    c=count_fit(Bi)
    if c>=14:
        found[Bi]=c
print("candidate beacons with >=14 fits:")
for B,c in found.most_common(): print(B,c)
for B,c in found.items():
    if c>=17:
        print("\nProbable true beacon",B,"fits",c)
        fits=[]; bads=[]
        for s in sts:
            if sum((s['g'][k]-B[k])**2 for k in range(3))==s['r']: fits.append(s['id'])
            else: bads.append(s['id'])
        print("fits",len(fits),sorted(fits))
        print("nonfits",len(bads),sorted(bads))

# For each candidate with >=14, list classification
if found:
    for B,c in found.most_common(4):
        fit=[s['id'] for s in sts if sum((s['g'][k]-B[k])**2 for k in range(3))==s['r']]
        print("\nBeacon",B,"count",c,"ids",sorted(fit))
json.dump({'stations':[{'id':s['id'],'g':s['g'],'r':s['r']} for s in sts]}, open('p21_stations_global.json','w'))
