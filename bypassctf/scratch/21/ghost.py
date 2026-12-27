import json, numpy as np, random
cal=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq18_calibration.json'))
A=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq18_instrument-a.json'))
B=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq18_instrument-b.json'))
perm=[7,6,1,5,2,4,0,3]; gain=3; bias=-5; q=cal['quantum']; bound=27
a_rows=A['rows']; b_rows=B['rows']; acnt=A['bad_count']; bcnt=B['bad_count']
print("A rows",len(a_rows),"bad",acnt,"accept",len(a_rows)-acnt,"; B rows",len(b_rows),"bad",bcnt,"accept",len(b_rows)-bcnt)
# B canonical features
inv=[0]*8
for j,i in enumerate(perm): inv[i]=j
def canon_features(fb):
    return [fb[inv[i]] for i in range(8)]
# RANSAC on A
random.seed(0)
cands={}
for trial in range(30000):
    idx=random.sample(range(len(a_rows)),9)
    M=np.array([[1.0]+a_rows[i]['features'] for i in idx])
    y=np.array([a_rows[i]['reading'] for i in idx],dtype=float)
    try: sol=np.linalg.solve(M,y)
    except np.linalg.LinAlgError: continue
    r=[int(round(v)) for v in sol]
    if any(abs(sol[k]-r[k])>1e-4 for k in range(9)): continue
    if not all(-bound<=x<=bound for x in r): continue
    # count A matches
    ca=sum(1 for row in a_rows if r[0]+sum(r[i+1]*row['features'][i] for i in range(8))==row['reading'])
    if ca>=15:
        key=tuple(r)
        if key not in cands:
            cands[key]=ca
            # count B matches
            cb=0
            for row in b_rows:
                cf=canon_features(row['features'])
                val=r[0]+sum(r[i+1]*cf[i] for i in range(8))
                rep=(gain*val+bias)//q*q
                if rep==row['reading']: cb+=1
            print("cand",r,"A matches",ca,"B matches",cb)
            if ca==len(a_rows)-acnt and cb==len(b_rows)-bcnt:
                print("GENUINE MODEL FOUND",r,ca,cb)
print("distinct candidates matched>=15:",len(cands))
