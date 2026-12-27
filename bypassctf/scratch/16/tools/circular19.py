import sys,json,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib
from collections import Counter,defaultdict

def main():
    byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs=lib.parse(lib.decrypt(byseq,19,'\n'.join(state['18']).encode(),b'PI'))
    sr=json.loads(cs[0][1]['short-reads.json']); pr=json.loads(cs[0][1]['paired-reads.json'])
    reads=sr['reads']; depth=sr['nominal_depth']; L=sr['length']; anchor=sr['anchor']; k=sr['k']
    comp=str.maketrans('ACGT','TGCA')
    def rc(s): return s.translate(comp)[::-1]
    cnt=Counter(reads)
    classes=defaultdict(int)
    for r,c in cnt.items(): classes[min(r,rc(r))]+=c
    ms={can:round(t/depth) for can,t in classes.items()}
    sel={can:m for can,m in ms.items() if m>0}
    cls=sorted(sel); n=len(cls)
    X=[s['x'] for s in json.load(open('/home/thinh/ctf/bypassctf/scratch/16/tools/circ_sols.json'))]
    # choose candidate containing anchor prefix in em
    for x in X:
        em=Counter()
        for i,c in enumerate(cls):
            m=sel[c]; xi=x[i]
            if xi: em[c]+=xi
            if m-xi: em[rc(c)]+=m-xi
        if any(s[:16]==anchor[:16] for s in em): break
    adj=defaultdict(Counter)
    for i,c in enumerate(cls):
        m=sel[c]; xi=x[i]
        if xi: adj[c[:16]][c[16]]+=xi
        if m-xi:
            r=rc(c); adj[r[:16]][r[16]]+=m-xi
    # bridges oriented
    first_to_second=defaultdict(list); second_to_first=defaultdict(list)
    for b in pr['bridges']:
        l,r,d=b['left'],b['right'],b['start_distance']
        # decide orientation by presence in em
        if em.get(l,0)>0 and em.get(r,0)>0:
            u,v=l,r
        else:
            u,v=rc(r),rc(l)
        first_to_second[u].append((v,d)); second_to_first[v].append((u,d))
    print("bridge pairs:")
    for u,vs in first_to_second.items(): print("  ",u,"->",vs)
    # DFS
    W=[None]*L; exp=[None]*L
    W[0]=anchor
    def setexp(pos,val):
        if exp[pos] is not None and exp[pos]!=val: return False
        exp[pos]=val; return True
    # check exp[0]
    ok0 = setexp(0,anchor)
    # consume anchor edge
    v0=anchor[:16]; ch0=anchor[16]
    if adj[v0][ch0]<=0: print("anchor edge missing!"); return
    adj[v0][ch0]-=1
    if adj[v0][ch0]==0: del adj[v0][ch0]
    # apply bridge constraints for W[0]
    for (v,d) in first_to_second.get(anchor,[]): setexp(d%L,v)
    for (u,d) in second_to_first.get(anchor,[]): setexp((-d)%L,u)
    nodes=[0]; t0=time.time()
    import sys as _s; _s.setrecursionlimit(10000)
    sols=[]
    def check_placed_exp(i,w):
        # exp[i] must match w (already placed) ; and set exps for bridges
        if exp[i] is not None and exp[i]!=w: return False
        # set forward
        for (vv,d) in first_to_second.get(w,[]):
            p=(i+d)%L
            if W[p] is not None:
                if W[p]!=vv: return False
            else:
                if exp[p] is not None and exp[p]!=vv: return False
                exp[p]=vv
        for (uu,d) in second_to_first.get(w,[]):
            p=(i-d)%L
            if W[p] is not None:
                if W[p]!=uu: return False
            else:
                if exp[p] is not None and exp[p]!=uu: return False
                exp[p]=uu
        return True
    def dfs(i, v):
        # i is position just placed; v = W[i][1:]
        nodes[0]+=1
        if nodes[0]%200000==0 and time.time()-t0>400: raise TimeoutError
        if i==L-1:
            # cyclic closure: W_742 (=W_0=anchor) must equal W[741][1:]+ch; i.e. v==anchor[:16] and anchor[16] is next char
            if v==v0:
                tot=sum(sum(ds.values()) for ds in adj.values())
                if tot==0 and all(exp[j] is None or W[j]==exp[j] for j in range(L)):
                    sols.append("".join(W[j][0] for j in range(L)))
            return
        for ch,c in list(adj[v].items()):
            if c<=0: continue
            w=v+ch
            if exp[i+1] is not None and exp[i+1]!=w: continue
            # place
            W[i+1]=w; adj[v][ch]-=1
            if adj[v][ch]==0: del adj[v][ch]
            oldexp=[]
            ok=True
            # record exp changes for rollback
            for (vv,d) in first_to_second.get(w,[]):
                p=(i+1+d)%L
                if W[p] is not None:
                    if W[p]!=vv: ok=False; break
                else:
                    if exp[p] is not None and exp[p]!=vv: ok=False; break
                    if exp[p] is None: exp[p]=vv; oldexp.append(p)
            if ok:
                for (uu,d) in second_to_first.get(w,[]):
                    p=(i+1-d)%L
                    if W[p] is not None:
                        if W[p]!=uu: ok=False; break
                    else:
                        if exp[p] is not None and exp[p]!=uu: ok=False; break
                        if exp[p] is None: exp[p]=uu; oldexp.append(p)
            if ok:
                dfs(i+1, w[1:])
                if len(sols)>=5: 
                    pass
            for p in oldexp: exp[p]=None
            # restore edge
            if v not in adj: adj[v]=Counter()
            adj[v][ch]+=1
            W[i+1]=None
            if len(sols)>=1 and False: break
            if time.time()-t0>400: raise TimeoutError
    try:
        dfs(0, anchor[1:])
    except TimeoutError:
        print("TIMEOUT nodes",nodes[0])
    print("nodes",nodes[0],"time",time.time()-t0,"solutions",len(sols))
    for s in sols[:3]:
        print("seq:",s)
    return sols

if __name__=='__main__':
    main()
