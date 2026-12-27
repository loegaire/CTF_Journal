import re,json,sys,time
from collections import Counter
sys.setrecursionlimit(10000)
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_057.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={e['name']:e['json'] for e in obj}
sr=d['short-reads.json']; br=d['paired-reads.json']
L=sr['length']; k=sr['k']; depth=sr['nominal_depth']; anchor=sr['anchor']; reads=sr['reads']
def rc(s): return s.translate(str.maketrans('ACGT','TGCA'))[::-1]
def canon(s): return min(s,rc(s))
cnt=Counter(canon(r) for r in reads)
mult={c:round(v/depth) for c,v in cnt.items() if round(v/depth)>0}
print("L",L,"k",k,"anchor",anchor,"anchor canon",canon(anchor),"anchor count",cnt[canon(anchor)],"mult",mult.get(canon(anchor)))
print("anchor in mult?",canon(anchor) in mult,"rc anchor in mult",canon(rc(anchor)) in mult)
print("sum mult",sum(mult.values()),"n",len(mult))
# repeat k-mers
rep={c:m for c,m in mult.items() if m>1}
print("repeated classes",len(rep),"sum extra",sum(m-1 for m in rep.values()))
for c,m in sorted(rep.items(),key=lambda x:-x[1])[:40]: print(m,c,"rc",rc(c)==c)
# children possibilities count at start
start=anchor
# initial consume
def run_dfs(maxsol=50,timeout=60):
    counts=dict(mult)
    c0=canon(start)
    if counts.get(c0,0)<=0: print("anchor unavailable"); return
    counts[c0]-=1
    total=sum(counts.values()); print("remaining after anchor",total)
    T=[start]
    sols=[]; nodes=0; branches=0
    t0=time.time(); stop=False
    sys.setrecursionlimit(5000)
    # iterative recursion
    def dfs(last16):
        nonlocal nodes,branches,stop
        if stop: return
        nodes+=1
        if nodes%200000==0: print("nodes",nodes,"len",sum(len(x) for x in T)-16*0,"time",round(time.time()-t0,1),"sols",len(sols),flush=True)
        if time.time()-t0>timeout: stop=True; return
        if len(T[0]) if False else None: pass
        cur_len=sum(len(x)-16 for x in T)  # terrible; not used
        if len(sols)>=maxsol: stop=True; return
    # implement iterative explicit stack with mutable list + counts easier for efficiency? do recursive with T as list chars
    chars=list(start)
    counts2=dict(mult); counts2[c0]-=1
    target=L+k-1
    def rec(pos):
        nonlocal nodes,branches,stop
        if stop: return
        nodes+=1
        if nodes%200000==0: print("nodes",nodes,"pos",pos,"time",round(time.time()-t0,1),"sols",len(sols),flush=True)
        if time.time()-t0>timeout: stop=True; return
        if len(sols)>=maxsol: stop=True; return
        if pos==target:
            if ''.join(chars[-16:])==''.join(chars[:16]):
                sols.append(''.join(chars[:L]))
                print("SOL",len(sols),''.join(chars[:L])[:80],flush=True)
            return
        suf=''.join(chars[pos-16:pos])
        opts=[]
        for b in 'ACGT':
            km=suf+b; cc=canon(km)
            if counts2.get(cc,0)>0: opts.append((b,cc))
        if len(opts)>1: branches+=1
        for b,cc in opts:
            counts2[cc]-=1; chars.append(b)
            rec(pos+1)
            chars.pop(); counts2[cc]+=1
            if stop or len(sols)>=maxsol: break
    rec(17)
    print("done nodes",nodes,"branches",branches,"sols",len(sols),"time",round(time.time()-t0,2))
    return sols
sols=run_dfs(maxsol=20,timeout=30)
print("solutions count",len(sols))
for s in sols[:5]:
    print("sol",len(s),s[:60])
