import json, hashlib
from collections import Counter
j=json.load(open('rec16_art1_0_observations.json'))
base=j['base']; un=j['unlabelled']
print("nbase",len(base),"nun",len(un))
B=[(lab,x,y) for lab,x,y in base]
U=[(x,y) for x,y in un]

def try_dir(direction):
    results=[]
    for exch in (False,True):
        for sx in range(2,7):
            for sy in range(2,7):
                cnt=Counter()
                for (x,y) in U:
                    q=(y,x) if exch else (x,y)
                    if direction=='plate_to_base':
                        # probe = scale*q, residual T = B - probe
                        px,py=sx*q[0], sy*q[1]
                        for lab,bx,by in B:
                            cnt[(bx-px, by-py)]+=1
                    else:
                        # probe = scale*base(swapped), residual T = U - probe
                        for lab,bx,by in B:
                            qb=(by,bx) if exch else (bx,by)
                            px,py=sx*qb[0], sy*qb[1]
                            cnt[(x-px, y-py)]+=1
                for T,c in cnt.items():
                    if c>=20:
                        results.append((c,direction,exch,sx,sy,T))
    results.sort(key=lambda r:-r[0])
    return results

for d in ('plate_to_base','base_to_plate'):
    res=try_dir(d)
    print(d,"top candidates:",res[:10])

# verify the found candidate: base_to_plate, exch=True, sx=5, sy=6, T=(209,135)
exch=True; sx=5; sy=6; T=(209,135)
Uset=Counter(U)
matched=[]
usedU=[]
for lab,bx,by in B:
    qb=(by,bx) if exch else (bx,by)
    px= sx*qb[0]+T[0]; py= sy*qb[1]+T[1]
    if (px,py) in Uset:
        matched.append((lab, (px,py)))
        usedU.append((px,py))
print("matched count",len(matched),"distinct labels",len(set(m[0] for m in matched)),"distinct U",len(set(usedU)))
unused=[u for u in U if u not in set(usedU)]
print("unused U count",len(unused))
labels=sorted(m[0] for m in matched)
ans=",".join(labels)
print("ANSWER:",ans)
print("sha",hashlib.sha256(ans.encode()).hexdigest())
print("target",j['answer_sha256'])
print("MATCH",hashlib.sha256(ans.encode()).hexdigest()==j['answer_sha256'])
if hashlib.sha256(ans.encode()).hexdigest()==j['answer_sha256']:
    open('p36_aniso_ans.txt','w').write(ans)
