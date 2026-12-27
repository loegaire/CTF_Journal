import json, hashlib
d=json.load(open('scratch/archive/folio02.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('probes',len(probes),'target len',len(target),'sha',want)
# try y=T(x) model
F={}; G={}; ok=True
for x,y in probes:
    L,R=x>>4,x&15; Lp,Rp=y>>4,y&15
    fR=L^Lp; gLp=R^Rp
    if R in F and F[R]!=fR: ok=False
    if Lp in G and G[Lp]!=gLp: ok=False
    F[R]=fR; G[Lp]=gLp
print('forward model consistent',ok,'F len',len(F),'G len',len(G))
if not ok:
    # try x=T(y)
    F={}; G={}; ok2=True
    for y,x in probes:
        pass
# Try assuming target are outputs y of T; invert if model forward consistent
def invert(y,F,G):
    Lp,Rp=y>>4,y&15
    R=Rp^G[Lp]
    L=Lp^F[R]
    return (L<<4)|R
if ok and len(F)==16 and len(G)==16:
    out=bytes(invert(t,F,G) for t in target)
    print('decoded',out)
    out2=bytes(invert(t,F,G)%128 for t in target)
    # sha of decoded ascii?
    print('sha out',hashlib.sha256(out).hexdigest())
    # maybe need strip? 
    # also try target as inputs -> outputs
    out_fwd=bytes((((t>>4)^F[t&15])<<4 | ((t&15)^G[((t>>4)^F[t&15])&15])) for t in target)
    print('fwd',out_fwd, hashlib.sha256(out_fwd).hexdigest()==want)
    print('out',out)
