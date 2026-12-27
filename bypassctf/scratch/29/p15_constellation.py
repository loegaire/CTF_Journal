import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools, math
import numpy as np
from scipy.spatial import cKDTree
from chainlib import parse_record
plain=open('chunk8_plain.bin','rb').read()
title,arts=parse_record(8,plain)
obs0=arts[1]['obs']
cat=obs0[0]['json']; plate=obs0[1]['json']
stars=cat['stars']
ids=[s[0] for s in stars]; XYZ=np.array([[s[1],s[2]] for s in stars],dtype=float)
id2i={s:i for i,s in enumerate(ids)}
det=np.array(plate['detected_stars'],dtype=float)
fid=np.array(plate['fiducials'],dtype=float)
cand_ids=plate['possible_fiducial_ids']
cand_idx=np.array([id2i[x] for x in cand_ids])
cand_xyz=XYZ[cand_idx]
scale_lo,scale_hi=plate['scale_bounds']; tol=plate['matching_tolerance']; NG=plate['genuine_stars']
print("catalog",len(stars),"detected",len(det),"fiducials",len(fid),"cand",len(cand_ids),"scale",scale_lo,scale_hi,"tol",tol,"genuine",NG)

def apply_sim(p, s, ang, t, refl):
    q=p.copy()
    if refl: q[:,1]=-q[:,1]
    ca,sa=math.cos(ang),math.sin(ang)
    x=s*(ca*q[:,0]-sa*q[:,1])+t[0]
    y=s*(sa*q[:,0]+ca*q[:,1])+t[1]
    return np.stack([x,y],axis=1)

sols=[]
seen=set()
for refl in (False,True):
    for i1,i2 in itertools.permutations(range(5),2):
        p1,p2=fid[i1],fid[i2]
        u=p2-p1
        for a,b in itertools.permutations(range(len(cand_ids)),2):
            q1=cand_xyz[a].copy(); q2=cand_xyz[b].copy()
            if refl: q1[1]=-q1[1]; q2[1]=-q2[1]
            v=q2-q1
            nv=math.hypot(*v); nu=math.hypot(*u)
            if nv<1e-9: continue
            s=nu/nv
            if not (scale_lo-1e-9 <= s <= scale_hi+1e-9): continue
            ang=math.atan2(u[1],u[0])-math.atan2(v[1],v[0])
            # rotation matrix R(ang) applied to q; t = p1 - s*R*q1
            ca,sa=math.cos(ang),math.sin(ang)
            rq1=np.array([ca*q1[0]-sa*q1[1], sa*q1[0]+ca*q1[1]])
            t=p1-s*rq1
            # check all fiducials against candidates
            mapped=apply_sim(cand_xyz, s, ang, t, refl)
            # for each fiducial find candidates within tol
            d=np.linalg.norm(fid[:,None,:]-mapped[None,:,:],axis=2)
            mins=d.min(axis=1); arg=d.argmin(axis=1)
            if mins.max()>tol: continue
            if len(set(arg.tolist()))!=5: continue
            key=(round(s,6), round(ang,6), round(t[0],4), round(t[1],4), refl)
            if key in seen: continue
            seen.add(key)
            # count detected star matches
            allmap=apply_sim(XYZ, s, ang, t, refl)
            tree=cKDTree(allmap)
            dd,ii=tree.query(det, distance_upper_bound=tol)
            matched=[(j,int(ii[j]),float(dd[j])) for j in range(len(det)) if dd[j]<=tol]
            # dedupe catalog star ids? count detections matched
            if len(matched)==NG:
                fids=[cand_ids[arg[k]] for k in range(5)]
                star_ids=sorted(set(ids[m[1]] for m in matched))
                sols.append((s,ang,t,refl,fids,star_ids,matched))
                print("CANDIDATE FIT: scale=%.5f ang=%.4f t=(%.3f,%.3f) refl=%s"%(s,ang,t[0],t[1],refl))
                print("  fiducial IDs:", sorted(fids))
                print("  matched star count:", len(star_ids), "detections:", len(matched))
print("total fits:", len(sols))

if sols:
    sets=[tuple(s[5]) for s in sols]
    print("distinct star-ID sets across fits:", len(set(sets)))
    for st in set(sets):
        print("  ", len(st), st[:5], "...")
    allsame = len(set(sets))==1
    fids=sorted(sols[0][4])
    if allsame:
        ans=",".join(sets[0])+"|"+",".join(fids)
        print("ANSWER:", ans)
        open('p15_constellation_ans.txt','w').write(ans)
        print("len", len(ans))
    else:
        # union/intersection
        from functools import reduce
        inter=set(sets[0])
        for s in sets[1:]: inter &= set(s)
        print("intersection size", len(inter))
