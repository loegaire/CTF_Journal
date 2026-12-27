import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, hashlib
from chainlib import parse_record
plain=open('chunk4_plain.bin','rb').read()
title,arts=parse_record(4,plain)
obs=arts[1]['obs'][0]['json']
base=obs['base']; plate=obs['plate']; target=obs['answer_sha256']
print("base",len(base),"plate",len(plate), "sample", base[0], plate[0])
pset={tuple(p) for p in plate}
best=[]
for swap in (False,True):
    for sx in (1,-1):
        for sy in (1,-1):
            for s in (2,3,4,5):
                def tf(x,y):
                    a,b=(y,x) if swap else (x,y)
                    return (s*sx*a, s*sy*b)
                B=[(lab,)+tf(x,y) for lab,x,y in base]
                for bi in range(len(B)):
                    _,bx,by=B[bi]
                    for pj in plate:
                        tx,ty = pj[0]-bx, pj[1]-by
                        matches=[lab for lab,qx,qy in B if (qx+tx,qy+ty) in pset]
                        if len(matches)>=22:
                            best.append((len(matches), swap,sx,sy,s,tx,ty,tuple(matches)))
best.sort(key=lambda z:-z[0])
print("configs with >=22 matches:", len(best))
for b in best[:6]:
    print(b[:7], "nmatches", b[0])
if best:
    b=best[0]
    labels=sorted(b[7])
    ans=",".join(labels)
    h=hashlib.sha256(ans.encode()).hexdigest()
    print("ans:", ans)
    print("sha match:", h==target)
    if h==target: open('p7_landmarks_ans.txt','w').write(ans); print("SAVED")
