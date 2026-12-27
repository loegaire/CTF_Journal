import sys; sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11/work')
from recover_test import *

def derivs(d):
    dx={}; dy={}; dxx={}; dxy={}; dyy={}
    for (a,b),c in d.items():
        if a: dx[(a-1,b)]=(dx.get((a-1,b),0)+c*a)%P
        if b: dy[(a,b-1)]=(dy.get((a,b-1),0)+c*b)%P
        if a>=2: dxx[(a-2,b)]=(dxx.get((a-2,b),0)+c*a*(a-1))%P
        if a and b: dxy[(a-1,b-1)]=(dxy.get((a-1,b-1),0)+c*a*b)%P
        if b>=2: dyy[(a,b-2)]=(dyy.get((a,b-2),0)+c*b*(b-1))%P
    return dx,dy,dxx,dxy,dyy

def ev(d,x,y):
    s=ZERO
    for (a,b),c in d.items():
        s=s+K(c)*(x**a)*(y**b)
    return s

def recover_jets(F, forms):
    ds=[derivs(d) for d in forms]
    pts = None
    jets={}
    return ds

if __name__=='__main__':
    rng = random.Random(12345)
    points = ch.geometry(rng)
    a_jets, b_jets = ch.make_jets(points, rng)
    vellum = ch.encode(list(a_jets.values()), rng)
    F = {(a,b,25-a-b): coef % P for a,b,coef in vellum}
    pts, mons, basis, forms = recover_points(F)
    ds=[derivs(d) for d in forms]
    recovered={}
    for (x,y) in pts:
        got=None
        for (dx,dy,dxx,dxy,dyy) in ds:
            gy=ev(dy,x,y)
            if not gy: continue
            gx=ev(dx,x,y)
            s=-gx/gy
            gxx=ev(dxx,x,y); gxy=ev(dxy,x,y); gyy=ev(dyy,x,y)
            c=-(gxx+K(2)*s*gxy+s*s*gyy)/(K(2)*gy)
            got=(s,c); break
        if got is None:
            print("no form with gy!=0 at", x,y); continue
        recovered[(x,y)]=got
    # compare with truth
    bad=0
    for pt in points:
        jet=a_jets[pt]
        s,c=jet[2],jet[3]
        rs,rc=recovered[pt]
        if rs!=s or rc!=c:
            bad+=1
            if bad<5: print("MISMATCH", pt, "truth",s,c,"got",rs,rc)
    print("jets recovered:", len(recovered), "mismatches:", bad)
