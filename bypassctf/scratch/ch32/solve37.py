import json, itertools
rec=json.load(open('scratch/ch32/page37.json'))
o=rec['observations']; p=o['p']; S=[v%p for v in o['S']]; T=[v%p for v in o['T']]; A0=o['A0']%p
def ev(c,x): return sum(a*pow(x,k,p) for k,a in enumerate(c))%p
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def pmul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]=(r[i+j]+x*y)%p
    return r
# find 6 x with distinct nonzero discriminant
xs=[]
for x in range(p):
    s=ev(S,x); t=ev(T,x); disc=(s*s-4*t)%p
    if disc!=0:
        xs.append(x)
    if len(xs)==6: break
print('xs',xs)
roots_at=[]
for x in xs:
    s=ev(S,x); t=ev(T,x)
    rs=[z for z in range(p) if (z*z-s*z+t)%p==0]
    roots_at.append(rs)
    print('x',x,'S',s,'T',t,'roots',rs)
# x=0 must be in xs
assert xs[0]==0
assert A0 in roots_at[0]
# choose which root is A at x=0: A0
base_idx=0
choices=[]
for i in range(1,6):
    choices.append([roots_at[i][0],roots_at[i][1]])
found=None
for combo in itertools.product(*choices):
    pts=[(xs[0],A0)]+[(xs[i],combo[i-1]) for i in range(1,6)]
    A=interp(pts,p)
    if A is None: continue
    B=[(S[k]-(A[k] if k<len(A) else 0))%p for k in range(6)]
    if pmul(A,B)[:len(T)]==T:
        print('FOUND A',A,'B',B)
        found=(A,B); break
if found:
    open('scratch/ch32/result37.txt','w').write(json.dumps([found[0],found[1]],separators=(',',':')))
    print('saved')
