import json
rec=json.load(open('scratch/ch32/page10.json'))
o=rec['observations']; p=o['p']; a=o['a']; b=o['b']; G=tuple(o['G']); pts=[tuple(q) for q in o['points']]
def inv(x): return pow(x,-1,p)
def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    x1,y1=P; x2,y2=Q
    if x1==x2 and (y1+y2)%p==0: return None
    if P==Q:
        lam=((3*x1*x1+a)*inv(2*y1))%p
    else:
        lam=((y2-y1)*inv((x2-x1)%p))%p
    x3=(lam*lam-x1-x2)%p
    y3=(lam*(x1-x3)-y1)%p
    return (x3,y3)
assert (G[1]*G[1]-G[0]**3-a*G[0]-b)%p==0
for q in pts:
    assert (q[1]*q[1]-q[0]**3-a*q[0]-b)%p==0, q
# walk
table={}
P=None
for k in range(0,16000):
    table[P]=k
    P=add(P,G)
res=[]
for q in pts:
    if q in table: res.append(table[q])
    else:
        # check negative maybe? k in range, or point not found due to order? print
        res.append(None)
print('res',res)
open('scratch/ch32/result10.txt','w').write(json.dumps(res,separators=(',',':')))
