import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq27_triangular_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq27_network_answer.txt').read().strip()
blocks=chain.get_seq(28,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
P=json.loads(fd['parse.json'])
syms=P['symbols']; terms=P['terminals']; lc=P['leaf_costs']; rules=P['rules']; root=P['root']
n=len(terms); print("syms",syms,"n terms",n,"root",root,"rules",len(rules))
# rule cost dict
rc={}
for par,l,r,c in rules: rc[(par,l,r)]=min(rc.get((par,l,r),10**9),c)
INF=10**18
# DP[span][sym] = (cost, string) for leaf-mode: mode 0 = position index, 1 = terminal value
def solve(mode):
    # span (i,j) inclusive
    dp={}
    for i in range(n):
        for s in syms:
            arg = i if mode==0 else terms[i]
            dp[(i,i,s)]=(lc[s][terms[i]], f"{s}({arg})")
    for L in range(2,n+1):
        for i in range(0,n-L+1):
            j=i+L-1
            for s in syms:
                best=None
                for k in range(i,j):
                    for l in syms:
                        a=dp.get((i,k,l))
                        if a is None: continue
                        for r in syms:
                            b=dp.get((k+1,j,r))
                            if b is None: continue
                            rr=rc.get((s,l,r))
                            if rr is None: continue
                            cost=a[0]+b[0]+rr
                            st=f"{s}({a[1]},{b[1]})"
                            key=(cost,st)
                            if best is None or key<best: best=key
                if best is not None: dp[(i,j,s)]=best
    return dp.get((0,n-1,root))
for mode in (0,1):
    res=solve(mode)
    print("mode",mode,"result cost", None if res is None else res[0], "len", None if res is None else len(res[1]))
    if res: print("  tree head:",res[1][:200],"... tail:",res[1][-100:])
