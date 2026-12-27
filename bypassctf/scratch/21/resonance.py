import json, random, zlib
from fractions import Fraction
cal=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq9_impulse-calibration.json'))
ring=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq9_shuffled-ring.json'))
trials=cal['trials']; faults=cal['faults']; klen=cal['kernel_length']
print("trials",len(trials),"faults",faults,"klen",klen)
# unknowns: c[1..8], bias (9 unknowns). equation: reading - stim[0] = bias + sum_{k=1..8} c[k]*stim[k]
def make_row(stim,rd):
    return [stim[k] for k in range(1,9)]+[1], rd - stim[0]
rows=[make_row(s,r) for s,r in trials]
def solve_frac(A,b):
    n=len(A)
    M=[[Fraction(x) for x in row]+[Fraction(bv)] for row,bv in zip(A,b)]
    r=0; piv=[]
    for col in range(n):
        sel=None
        for i in range(r,n):
            if M[i][col]!=0: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        inv=M[r][col]
        M[r]=[v/inv for v in M[r]]
        for i in range(n):
            if i!=r and M[i][col]!=0:
                f=M[i][col]
                M[i]=[M[i][j]-f*M[r][j] for j in range(n+1)]
        piv.append(col); r+=1
    if r<n: return None
    return [M[i][n] for i in range(n)]

def check(sol):
    if sol is None: return None
    # sol = c1..c8,bias
    if not all(x.denominator==1 for x in sol): return None
    c=[1]+[int(x) for x in sol[:8]]; bias=int(sol[8])
    if not all(-3<=v<=3 for v in c): return None
    if not (-50<=bias<=50): return None
    matches=sum(1 for s,rd in trials if bias+sum(ci*si for ci,si in zip(c,s))==rd)
    return (matches,c,bias)

random.seed(0)
best=None
for t in range(2000):
    idx=random.sample(range(len(rows)), 9)
    A=[rows[i][0] for i in idx]; b=[rows[i][1] for i in idx]
    sol=solve_frac(A,b)
    res=check(sol)
    if res:
        if best is None or res[0]>best[0]:
            best=res; print("trial",t,"matches",res[0],"c",res[1],"bias",res[2])
        if best and best[0]==len(trials)-faults: break
print("BEST",best)
matches,c,bias=best
assert matches==len(trials)-faults
# invert filter for each rotation
samples=ring['samples']; hist=ring['history_oldest_first']; target=ring['message_crc32']
print("samples len",len(samples),"hist",hist,"crc target",target,hex(target))
def invert(y):
    x=list(hist)  # oldest->newest, length 8: x[-8..-1]
    out=[]
    for t in range(len(y)):
        val=y[t]-bias
        for k in range(1,klen):
            val-=c[k]*x[-k]
        # c[0]=1
        out.append(val); x.append(val)
    return out
found=[]
for r in range(len(samples)):
    y=samples[r:]+samples[:r]
    xs=invert(y)
    bs=bytes(v & 0xff for v in xs) if all(-1000<=v<=1000 for v in xs) else None
    if any(not (32<=v<127) for v in xs): continue
    msg=bytes(xs).decode('ascii')
    if zlib.crc32(msg.encode())&0xffffffff==target:
        found.append((r,msg))
        print("FOUND rotation r=",r,"msg:",msg)
print("found",len(found))
if found:
    r,msg=found[0]
    ans=msg+'|'+','.join(map(str,c+[bias]))
    print("ANSWER:",ans)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq9_resonance_answer.txt','w').write(ans)
