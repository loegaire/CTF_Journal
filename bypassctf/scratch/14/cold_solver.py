import re, json, itertools, time, math
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_028.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={it['name']:it['json'] for it in js0}
cat=d['catalog.json']['stars']; pl=d['plate.json']
id2c={sid:complex(x,y) for sid,x,y in cat}
cat_list=[(sid,complex(x,y)) for sid,x,y in cat]
poss=pl['possible_fiducial_ids']; poss_c=[id2c[i] for i in poss]
fid=[complex(x,y) for x,y in pl['fiducials']]
det=[complex(x,y) for x,y in pl['detected_stars']]
lo,hi=pl['scale_bounds']; tol=pl['matching_tolerance']; gen=pl['genuine_stars']
print("nposs",len(poss),"nfid",len(fid),"ndet",len(det),"gen",gen,"tol",tol,"scale",lo,hi)
LOOSE=18.0
t0=time.time(); ncand=0
passes={}
for j1,j2 in itertools.combinations(range(5),2):
    for i1 in range(len(poss)):
        c1=poss_c[i1]
        for i2 in range(len(poss)):
            if i2==i1: continue
            c2=poss_c[i2]
            for refl in (False,True):
                if not refl:
                    den=c2-c1
                    if den==0: continue
                    alpha=(fid[j2]-fid[j1])/den
                else:
                    den=(c2.conjugate()-c1.conjugate())
                    if den==0: continue
                    alpha=(fid[j2]-fid[j1])/den
                s=abs(alpha)
                if s<0.6 or s>2.7: continue
                if not refl:
                    t=fid[j1]-alpha*c1
                    pos=[alpha*cc+t for cc in poss_c]
                else:
                    t=fid[j1]-alpha*c1.conjugate()
                    pos=[alpha*cc.conjugate()+t for cc in poss_c]
                # check mapping consistency of these two (approx; exact by construction)
                assign={j1:i1,j2:i2}
                ok=True
                for j in range(5):
                    if j in assign: continue
                    bestd=1e9; bestk=-1
                    for k in range(len(poss)):
                        if k in assign.values(): continue
                        dd=abs(pos[k]-fid[j])
                        if dd<bestd: bestd=dd; bestk=k
                    if bestd>LOOSE: ok=False; break
                    assign[j]=bestk
                ncand+=1
                if ok:
                    key=tuple(sorted((j,assign[j]) for j in range(5)))
                    if key not in passes:
                        passes[key]=(refl,alpha,t,fid[j1],fid[j2],i1,i2,assign)
print("candidates evaluated",ncand,"passing loose",len(passes),"time",time.time()-t0)
# summarize candidate assignments
for key,(refl,alpha,t,*rest) in list(passes.items())[:20]:
    print("PASS refl",refl,"scale",abs(alpha),"assign IDs",[(j,poss[key[j][1]] if False else None) for j in range(5)])
    print("  key idx",key, "ids", [poss[k[1]] for k in key])
