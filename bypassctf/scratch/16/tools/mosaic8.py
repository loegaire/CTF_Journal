import sys,json,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

def parseppm(b):
    p=2; toks=[]
    while len(toks)<3:
        while b[p] in b' \n\r\t': p+=1
        st=p
        while b[p] not in b' \n\r\t': p+=1
        toks.append(int(b[st:p]))
    p+=1
    return toks[0],toks[1],b[p:]

def edges(img,w,h):
    def px(r,c): return tuple(img[(r*w+c)*3:(r*w+c)*3+3])
    return [[px(0,c) for c in range(1,w-1)],
            [px(r,w-1) for r in range(1,h-1)],
            [px(h-1,c) for c in range(w-2,0,-1)],
            [px(r,0) for r in range(h-2,0,-1)]]

def dark(e): return all(max(p)<=6 for p in e)

def load_tiles(mural):
    tiles={}
    for k,v in mural.items():
        if k.startswith('tiles/'):
            w,h,img=parseppm(v); tiles[k[6:-4]]=edges(img,w,h)
    return tiles

def solve(mural, mc, verbose=True):
    TH=mc['threshold']; N=mc['size']; anchor=mc['anchor']
    tiles=load_tiles(mural); tids=sorted(tiles)
    # oriented states: id = ti*4 + k
    OE={}; darks={}
    for t in tids:
        E0=tiles[t]; darks[t]=[dark(e) for e in E0]
        OE[t]=[[E0[(s-k)%4] for s in range(4)] for k in range(4)]
    # state list
    states=[(t,k) for t in tids for k in range(4)]
    idx={s:i for i,s in enumerate(states)}
    S=len(states)
    def dist(a,b): return sum(abs(a[i][ch]-b[21-i][ch]) for i in range(22) for ch in range(3))
    # build succ/pred bitsets: H[a] = bitmask of b s.t. right(a) matches left(b); V[a]=bottom(a) to top(b)
    H=[0]*S; V=[0]*S
    t0=time.time()
    # group by edge to speed? brute force 196*196*2 ~ 77k distance comps * 66 ops = fine
    for ai,(ta,ka) in enumerate(states):
        er=OE[ta][ka][1]; eb=OE[ta][ka][2]
        hm=0; vm=0
        for bi,(tb,kb) in enumerate(states):
            if ta==tb: continue
            if dist(er,OE[tb][kb][3])<=TH: hm|=1<<bi
            if dist(eb,OE[tb][kb][0])<=TH: vm|=1<<bi
        H[ai]=hm; V[ai]=vm
    # pred bitsets
    Hp=[0]*S; Vp=[0]*S
    for a in range(S):
        m=H[a]
        while m:
            lb=m&-m; b=lb.bit_length()-1; Hp[b]|=1<<a; m^=lb
        m=V[a]
        while m:
            lb=m&-m; b=lb.bit_length()-1; Vp[b]|=1<<a; m^=lb
    if verbose: print("compat built",time.time()-t0,"avgH",sum(x.bit_count() for x in H)/S,"avgV",sum(x.bit_count() for x in V)/S)
    # classify tiles
    corners=[t for t in tids if sum(darks[t])==2]
    border=[t for t in tids if sum(darks[t])==1]
    inner=[t for t in tids if sum(darks[t])==0]
    assert len(corners)==4 and len(border)==20 and len(inner)==25
    outward={}
    # outward sides for positions
    def outward_sides(r,c):
        o=[]
        if r==0: o.append(0)
        if c==N-1: o.append(1)
        if r==N-1: o.append(2)
        if c==0: o.append(3)
        return o
    # domains as bitsets
    dom=[0]*(N*N)
    for r in range(N):
        for c in range(N):
            p=r*N+c; osides=outward_sides(r,c)
            m=0
            if len(osides)==2:
                for t in corners:
                    ds=[s for s in range(4) if darks[t][s]]
                    for k in range(4):
                        if set((s+k)%4 for s in ds)==set(osides):
                            m|=1<<idx[(t,k)]
            elif len(osides)==1:
                o=osides[0]
                for t in border:
                    d=[s for s in range(4) if darks[t][s]][0]
                    k=(o-d)%4
                    m|=1<<idx[(t,k)]
            else:
                for t in inner:
                    for k in range(4): m|=1<<idx[(t,k)]
            dom[p]=m
    # anchor
    # find k where dark sides -> left+top (sides 3,0)
    ad=[s for s in range(4) if darks[anchor][s]]
    ak=None
    for k in range(4):
        if set((s+k)%4 for s in ad)=={3,0}: ak=k
    assert ak is not None
    dom[0]=1<<idx[(anchor,ak)]
    if verbose: print("anchor k",ak)
    # adjacency lists with direction
    def neigh(p):
        r,c=divmod(p,N); out=[]
        if c>0: out.append((p-1,'L'))   # p is right of q: need H(qval)->pval
        if c<N-1: out.append((p+1,'R'))
        if r>0: out.append((p-N,'U'))
        if r<N-1: out.append((p+N,'D'))
        return out
    # AC-3: propagate
    from collections import deque
    q=deque()
    for p in range(N*N):
        for pp,d in neigh(p):
            q.append((p,pp,d))
    def propagate(p,pp,d):
        # values at p must have support in dom[pp]
        # if d=='R': p is left of pp -> for a in dom[p], exists b in dom[pp] with H[a] bit b
        # if d=='L': pp is left of p -> need exists b in dom[pp] with H[b] bit a -> a in union_{b} H[b]
        # if d=='D': p above pp -> V[a] intersects dom[pp]
        # if d=='U': pp above p -> exists b in dom[pp]: V[b] bit a
        m=dom[p]; dm=dom[pp]
        if d=='R':
            ok=0; mm=m
            while mm:
                lb=mm&-mm; a=lb.bit_length()-1; mm^=lb
                if H[a]&dm: ok|=lb
        elif d=='L':
            ok=0; mm=dm
            # union over b in dm of H[b]
            u=0
            while mm:
                lb=mm&-mm; b=lb.bit_length()-1; mm^=lb
                u|=H[b]
            ok=m&u
        elif d=='D':
            ok=0; mm=m
            while mm:
                lb=mm&-mm; a=lb.bit_length()-1; mm^=lb
                if V[a]&dm: ok|=lb
        else: # 'U'
            u=0; mm=dm
            while mm:
                lb=mm&-mm; b=lb.bit_length()-1; mm^=lb
                u|=V[b]
            ok=m&u
        if ok!=m:
            dom[p]=ok
            return True
        return False
    steps=0
    while q:
        p,pp,d=q.popleft()
        if propagate(p,pp,d):
            steps+=1
            if dom[p]==0: return None,dom
            for x,xd in neigh(p):
                if x==pp: continue
                q.append((x,p,{'L':'R','R':'L','U':'D','D':'U'}[xd]))
    if verbose:
        sz=[dom[p].bit_count() for p in range(N*N)]
        print("AC-3 done, steps",steps,"domain sizes: min",min(sz),"max",max(sz),"sum",sum(sz))
        for r in range(N): print(" ",[dom[r*N+c].bit_count() for c in range(N)])
    return dom, (idx,states,tids,OE,darks,H,V)

if __name__=='__main__':
    byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs=lib.parse(lib.decrypt(byseq,8,'\n'.join(state['7']).encode(),b'PI'))
    mural=cs[1][1]; mc=json.loads(mural['mural-card.json'])
    dom,extra=solve(mural,mc,True)
