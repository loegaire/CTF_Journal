import re, json, itertools, time
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_038.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
d={it['name']:it['json'] for it in js0}
cat=d['catalog.json']['stars']; pl=d['plate.json']
id2c={sid:complex(x,y) for sid,x,y in cat}
poss=pl['possible_fiducial_ids']; poss_c=[id2c[i] for i in poss]
fid=[complex(x,y) for x,y in pl['fiducials']]
det=[complex(x,y) for x,y in pl['detected_stars']]
lo,hi=pl['scale_bounds']; tol=pl['matching_tolerance']; gen=pl['genuine_stars']
print("nposs",len(poss),"nfid",len(fid),"ndet",len(det),"gen",gen,"tol",tol,"scale",lo,hi)
LOOSE=18.0
t0=time.time(); passes={}
for j1,j2 in itertools.combinations(range(5),2):
    for i1 in range(len(poss)):
        c1=poss_c[i1]
        for i2 in range(len(poss)):
            if i2==i1: continue
            c2=poss_c[i2]
            for refl in (False,True):
                den=(c2-c1) if not refl else (c2.conjugate()-c1.conjugate())
                if den==0: continue
                alpha=(fid[j2]-fid[j1])/den
                s=abs(alpha)
                if s<lo-0.2 or s>hi+0.2: continue
                if not refl:
                    t=fid[j1]-alpha*c1; pos=[alpha*cc+t for cc in poss_c]
                else:
                    t=fid[j1]-alpha*c1.conjugate(); pos=[alpha*cc.conjugate()+t for cc in poss_c]
                assign={j1:i1,j2:i2}; ok=True
                for j in range(5):
                    if j in assign: continue
                    bestd=1e9; bestk=-1
                    for k in range(len(poss)):
                        if k in assign.values(): continue
                        dd=abs(pos[k]-fid[j])
                        if dd<bestd: bestd=dd; bestk=k
                    if bestd>LOOSE: ok=False; break
                    assign[j]=bestk
                if ok:
                    key=tuple(sorted((j,assign[j]) for j in range(5)))
                    if key not in passes: passes[key]=(refl,alpha,t)
print("passes",len(passes),"time",time.time()-t0)
for key,(refl,alpha,t) in passes.items():
    print(" pass refl",refl,"scale",abs(alpha),"ids",[poss[k[1]] for k in key])
# refine each candidate and evaluate
def ls_refit(ids, refl):
    cs=[id2c[i] for i in ids]
    qs=[c.conjugate() if refl else c for c in cs]
    qbar=sum(qs)/5; pbar=sum(fid)/5
    num=sum((p-pbar)*(q-qbar).conjugate() for p,q in zip(fid,qs))
    den=sum(abs(q-qbar)**2 for q in qs)
    alpha=num/den; t=pbar-alpha*qbar
    return alpha,t
for key,(refl,_,_) in passes.items():
    ids=[poss[k[1]] for k in key]
    # note: key sorted by j; mapping fiducial j -> ids[j]
    order=sorted(key)
    ids=[poss[k[1]] for k in order]
    alpha,t=ls_refit(ids,refl)
    print("=== candidate refl",refl,"ids",ids,"alpha",alpha,"scale",abs(alpha))
    qs=[id2c[i] for i in ids]
    resids=[]
    for j in range(5):
        q=qs[j].conjugate() if refl else qs[j]
        resids.append(abs(alpha*q+t-fid[j]))
    print(" residuals",resids)
    # evaluate detections
    mapped=[]
    for sid,x,y in cat:
        cc=complex(x,y); q=cc.conjugate() if refl else cc
        mapped.append((sid,alpha*q+t))
    matches=[]
    for di,p in enumerate(det):
        best=(1e9,None)
        for sid,mp in mapped:
            dd=abs(mp-p)
            if dd<best[0]: best=(dd,sid)
        if best[0]<=tol: matches.append((di,best[1],best[0]))
    from collections import Counter
    cids=Counter(m[1] for m in matches)
    fidset=set(ids)
    extra=[m[1] for m in matches if m[1] not in fidset]
    print(" matches total",len(matches),"distinct",len(cids),"extra",len(extra),"distinct extra",len(set(extra)))
    print(" extra sorted",sorted(set(extra)))
    print(" fid sorted",sorted(ids))
