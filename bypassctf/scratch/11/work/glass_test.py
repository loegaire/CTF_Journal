import sys; sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11/work')
from recover_test import *
from recover_jets_test import derivs, ev
import time

rng = random.Random(12345)
points = ch.geometry(rng)
a_jets, b_jets = ch.make_jets(points, rng)
vellum = ch.encode(list(a_jets.values()), rng)
glass_jets = ch.change_chart(list(b_jets.values()), rng)
print("glass jets len", len(glass_jets))
glass = ch.encode(glass_jets, rng)
Fg = {(a,b,25-a-b): coef % P for a,b,coef in glass}
t0=time.time()
pts2, mons2, basis2, forms2 = recover_points(Fg)
print("recovered glass points", len(pts2), "t", time.time()-t0)
# check real point & conjugation
def conj_pt(p): return (p[0].conjugate(), p[1].conjugate())
real=[p for p in pts2 if conj_pt(p)==p]
print("real glass pts", len(real))
print("conj closed:", all(conj_pt(p) in pts2 for p in pts2))
# recover glass jets
ds=[derivs(d) for d in forms2]
gj={}
for (x,y) in pts2:
    for (dx,dy,dxx,dxy,dyy) in ds:
        gy=ev(dy,x,y)
        if not gy: continue
        gx=ev(dx,x,y); s=-gx/gy
        gxx=ev(dxx,x,y); gxy=ev(dxy,x,y); gyy=ev(dyy,x,y)
        c=-(gxx+K(2)*s*gxy+s*s*gyy)/(K(2)*gy)
        gj[(x,y)]=(s,c); break
# compare with truth glass_jets
truth={(j[0],j[1]):(j[2],j[3]) for j in glass_jets}
bad=sum(1 for p in truth if gj.get(p)!=truth[p])
print("glass jets recovered", len(gj), "mismatches", bad)
