import json, sys, zlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from plx import load_plx, decrypt_plx_seq
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq5_loom.json'))
w=d['width']; cal=d['calibration']; main_steps=d['main_steps']; term=d['exported_terminal']
adj=open('/home/thinh/ctf/bypassctf/scratch/21/seq5_adjacent_answer.txt').read()
by=load_plx()

def make(lsb):
    def getbit(x,i):
        return (x>>i)&1 if lsb else (x>>(w-1-i))&1
    def setbit(x,i):
        return x | ((1<<i) if lsb else (1<<(w-1-i)))
    def f(B,rule):
        out=0
        for i in range(w):
            l=getbit(B,(i-1)%w); c=getbit(B,i); r=getbit(B,(i+1)%w)
            if (rule>>(4*l+2*c+r))&1: out=setbit(out,i)
        return out
    def rot(row,k,dirn):
        out=0
        for i in range(w):
            j=(i+k)%w if dirn=='L' else (i-k)%w
            if getbit(row,j): out=setbit(out,i)
        return out
    return getbit,setbit,f,rot

def rewind(lsb,dirn,rotval,rule):
    getbit,setbit,f,rot=make(lsb)
    A=rot(term[0],rotval,'L' if dirn=='R' else 'R')  # inverse of rot(dirn,rotval)
    B=rot(term[1],rotval,'L' if dirn=='R' else 'R')
    for _ in range(main_steps):
        # inverse: (A',B') -> (B' xor F(A'), A')
        A,B = B ^ f(A,rule), A
    return A,B

# find rule/rot for each convention
cands=[]
for lsb in (True,False):
    getbit,setbit,f,rot=make(lsb)
    for dirn in ('L','R'):
        for swap_exp in (False,True):
            for rule in range(256):
                viable=None
                for e in cal:
                    A,B=e['initial']
                    for _ in range(e['steps']): A,B=B, A^f(B,rule)
                    rots=set()
                    for k in range(w):
                        e0,e1=e['exported']
                        if swap_exp: e0,e1=e1,e0
                        if rot(A,k,dirn)==e0 and rot(B,k,dirn)==e1: rots.add(k)
                    if not rots: viable=None; break
                    viable = rots if viable is None else (viable & rots)
                    if not viable: break
                if viable:
                    for rv in sorted(viable):
                        A0,B0=rewind(lsb,dirn,rv,rule)
                        # verify forward
                        A,B=A0,B0; 
                        for _ in range(main_steps): A,B=B,A^f(B,rule)
                        e0,e1=term
                        if swap_exp: e0,e1=e1,e0
                        okk=(rot(A,rv,dirn)==e0 and rot(B,rv,dirn)==e1)
                        cands.append((lsb,dirn,swap_exp,rule,rv,A0,B0,okk))
print("convention candidates:")
for c in cands: print("  ",c)
# try decrypt seq6 with each answer variant
seen=set()
for lsb,dirn,swap_exp,rule,rv,A0,B0,okk in cands:
    for (x,y) in [(A0,B0),(B0,A0)]:
        for order in ['rule,rot,x,y','rot,rule,x,y']:
            if order=='rule,rot,x,y': ans=f"{rule},{rv},{x},{y}"
            else: ans=f"{rv},{rule},{x},{y}"
            for prev in [ans+'\n'+adj, adj+'\n'+ans]:
                if prev in seen: continue
                seen.add(prev)
                try:
                    raw=decrypt_plx_seq(by,6,prev)
                    print("SUCCESS with:",repr(ans),"prevorder",prev==ans+'\n'+adj,"lsb",lsb,"dir",dirn,"swap",swap_exp)
                    open('/home/thinh/ctf/bypassctf/scratch/21/seq5_loom_answer.txt','w').write(ans)
                    raise SystemExit
                except SystemExit: raise
                except Exception: pass
print("no success; tried",len(seen))
