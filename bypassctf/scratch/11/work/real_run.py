import sys, json, time, random, itertools
sys.path.append('/home/thinh/.local/lib/python3.14/site-packages')
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11/work')
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11')
from pipeline_test import *
import challenge as ch
import jet_spec
from jet_spec import K, P
import hashlib, hmac, struct

t_all=time.time()
inst=json.load(open('/home/thinh/ctf/bypassctf/scratch/11/instance.json'))
print("format", inst['format'], "vellum", len(inst['vellum']), "glass", len(inst['glass']))
Fv={(a,b,25-a-b): c % P for a,b,c in inst['vellum']}
Fg={(a,b,25-a-b): c % P for a,b,c in inst['glass']}

def recover_jets(F):
    pts, mons, basis, forms = recover_points(F)
    ds=[derivs(d) for d in forms]
    jets={}
    for (x,y) in pts:
        for (dx,dy,dxx,dxy,dyy) in ds:
            gy=ev(dy,x,y)
            if not gy: continue
            gx=ev(dx,x,y); s=-gx/gy
            gxx=ev(dxx,x,y); gxy=ev(dxy,x,y); gyy=ev(dyy,x,y)
            c=-(gxx+K(2)*s*gxy+s*s*gyy)/(K(2)*gy)
            jets[(x,y)]=(s,c); break
    assert len(jets)==len(pts)==21, (len(jets), len(pts))
    return pts, jets, forms

print("recovering vellum...")
ptsA, jetsA, formsA = recover_jets(Fv)
print("  pts", len(ptsA), "t=%.1f"%(time.time()-t_all))
print("recovering glass...")
ptsG, jetsG, formsG = recover_jets(Fg)
print("  pts", len(ptsG), "t=%.1f"%(time.time()-t_all))

# verify conj symmetry of vellum: 3 real pts, 9 pairs
def conj_pt(p): return (p[0].conjugate(), p[1].conjugate())
print("vellum real pts", sum(1 for p in ptsA if conj_pt(p)==p), "conj closed", all(conj_pt(p) in ptsA for p in ptsA))
print("glass real pts", sum(1 for p in ptsG if conj_pt(p)==p), "conj closed", all(conj_pt(p) in ptsG for p in ptsG))

# conics
S=list(ptsG)
found, dt = find_conics(S, want=7, verbose=True)
print("conics found", len(found), "in %.2fs"%dt)
assert len(found)==7, "expected 7 conics"
cons=[(norm_vec(list(k)), set(v)) for k,v in found.items()]
from collections import Counter
cc=Counter()
for co,ps in cons:
    for i in ps: cc[i]+=1
print("multiplicities", Counter(cc.values()), "covered", len(cc))
assert all(v==2 for v in cc.values()) and len(cc)==21

def conj_co(co): return tuple((z[0], (-z[1])%P) for z in co)
conj_map={tuple(co):i for i,(co,ps) in enumerate(cons)}
pairs=[]; realcs=[]
for i,(co,ps) in enumerate(cons):
    c2=conj_co(co)
    assert c2 in conj_map, ("unmatched conic", i)
    j=conj_map[c2]
    if i==j: realcs.append(i)
    elif i<j: pairs.append((i,j))
print("conj pairs", pairs, "real", realcs)
assert len(pairs)>=1

i,j=pairs[0]
co1,ps1=cons[i]; co2,ps2=cons[j]
common=ps1 & ps2
print("shared P' points of conj pair:", common)
assert len(common)==1
hi=list(common)[0]
hx,hy=kp(S[hi][0]),kp(S[hi][1])
print("h rational?", hx[1]==0 and hy[1]==0)

def local_forms(co,hx,hy):
    c0,c1,c2,c3,c4,c5=co
    a=kadd(kadd(kmul((2,0),kmul(c0,hx)),kmul(c1,hy)),c3)
    b=kadd(kadd(kmul(c1,hx),kmul((2,0),kmul(c2,hy))),c4)
    return (a,b),(c0,c1,c2)
def mul_poly(x,y):
    out=[ZERO]*(len(x)+len(y)-1)
    for ii,xx in enumerate(x):
        for jj,yy in enumerate(y): out[ii+jj]=kadd(out[ii+jj],kmul(xx,yy))
    return out
(a1,b1),Q1=local_forms(co1,hx,hy)
(a2,b2),Q2=local_forms(co2,hx,hy)
f=ksub_poly(mul_poly([b1,a1],[Q2[2],Q2[1],Q2[0]]), mul_poly([b2,a2],[Q1[2],Q1[1],Q1[0]]))
f=ptrim(f)
print("cubic deg", len(f)-1, "pure imaginary?", all(z[0]%P==0 for z in f) or all(z[1]%P==0 for z in f))
roots=list(set(split_fp_roots(f)))
dirs=[(r,ONE) for r in roots]
if len(f)-1<3:
    dirs += [(ONE,ZERO)]*(3-(len(f)-1))
print("cubic degree", len(f)-1, "roots", len(roots))
qs=[]
for (u,v) in dirs:
    L1=kadd(kmul(a1,u),kmul(b1,v)); Q1v=kadd(kadd(kmul(Q1[0],kmul(u,u)),kmul(Q1[1],kmul(u,v))),kmul(Q1[2],kmul(v,v)))
    if Q1v==ZERO: continue
    t=ksub(ZERO,kdiv(L1,Q1v))
    q=(kadd(hx,kmul(t,u)), kadd(hy,kmul(t,v)))
    if all(eval_conic(list(co),q)==ZERO for co,ps in cons):
        qs.append(q)
print("qs found", len(qs))
assert len(qs)==3
for q in qs: print("  q rational?", q[0][1]==0 and q[1][1]==0)

L0=[[qs[k][0] for k in range(3)],[qs[k][1] for k in range(3)],[ONE,ONE,ONE]]
L0inv=mat_inv(L0)
def apply_C(v): return (kmul(v[1],v[2]), kmul(v[0],v[2]), kmul(v[0],v[1]))
Qpts=[h_to_aff(apply_C(mat_mulvec(L0inv, pt_h(p)))) for p in S]
Qset=set(Qpts)
print("Q distinct", len(Qset))
Qlines=lines_of_pointset(Qpts)
Plines=lines_of_pointset(list(ptsA))
print("Q lines", len(Qlines), [len(v) for v in Qlines.values()])
print("P lines", len(Plines), [len(v) for v in Plines.values()])
assert len(Qlines)==7 and len(Plines)==7
src=list(Plines.keys()); dst=list(Qlines.keys())
t0=time.time()
D,mapping=fit_projectivity(src,dst)
print("projectivity fit:", D is not None, "t=%.1f"%(time.time()-t0))
assert D is not None
R0=mat_transpose(mat_inv(D))
mapped=[h_to_aff(mat_mulvec(R0, pt_h(p))) for p in ptsA]
print("R0 maps P to Q:", set(mapped)==Qset)
assert set(mapped)==Qset

def to_K_mat(M): return [[K(x[0],x[1]) for x in row] for row in M]
Cre=[[K(0),K(0),K(0),K(0),K(1),K(0)],
     [K(0),K(0),K(0),K(1),K(0),K(0)],
     [K(0),K(1),K(0),K(0),K(0),K(0)]]
R0inv=mat_inv(R0)
L0invK=to_K_mat(L0inv); R0invK=to_K_mat(R0inv)
rec_b={}
for (p,(s,c)) in jetsG.items():
    jet=(K(p[0].a,p[0].b), K(p[1].a,p[1].b), s, c)
    j1=ch.transform_jet(jet, L0invK)
    j2=ch.transform_quadratic_jet(j1, Cre)
    j3=ch.transform_jet(j2, R0invK)
    rec_b[(j3[0],j3[1])]=(j3[2],j3[3])
print("recovered b-jets", len(rec_b))
print("keys match vellum points:", set(rec_b.keys())==set(ptsA))

records=[]
for pt in ptsA:
    s_a,c_a=jetsA[pt]
    s_b,c_b=rec_b[pt]
    if s_a!=s_b:
        print("SLOPE MISMATCH at", pt, s_a, s_b)
    records.append((pt[0], pt[1], c_b-c_a))
print("slope mismatches:", sum(1 for pt in ptsA if jetsA[pt][0]!=rec_b[pt][0]))
key=jet_spec.key_for(records)
print("key", key.hex())
ct=bytes.fromhex(inst['seal']['ciphertext'])
mac=bytes.fromhex(inst['seal']['mac'])
check=hmac.digest(key, b'jet-switch/v1/mac/'+ct, 'sha256')
print("mac ok:", hmac.compare_digest(check, mac))
pad=hashlib.shake_256(b'jet-switch/v1/pad/'+key).digest(len(ct))
flag=bytes(a^b for a,b in zip(ct,pad))
print("FLAG:", flag)
print("total t=%.1f"%(time.time()-t_all))
