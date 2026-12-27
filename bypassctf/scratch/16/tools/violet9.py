import sys,json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib
from collections import defaultdict

def solve(net):
    nodes=net['nodes']; edges=net['edges']
    nidx={n:i for i,n in enumerate(nodes)}
    adj=defaultdict(list)
    for e in edges: adj[nidx[e[1]]].append(e)
    EB,RB,DL=net['energy'],net['risk'],net['deadline']
    PC,PD,CF=net['permit_color'],net['permit_discount'],net['change_fee']
    i15,i32,i48=nidx[net['checkpoints'][0]],nidx[net['checkpoints'][1]],nidx[nodes[-1]]
    assert i48==48
    def pack(tt,en,ri,mask,stage,vused,last):
        return ((((((tt<<6)|en)<<6|ri)<<4|mask)<<2|stage)<<1|vused)<<3|last
    def unpack(k):
        last=k&7; k>>=3
        vused=k&1; k>>=1
        stage=k&3; k>>=2
        mask=k&15; k>>=4
        ri=k&63; k>>=6
        en=k&63; k>>=6
        return k,en,ri,mask,stage,vused,last
    def depart(t,e):
        period,phase,span=e[8],e[9],e[10]
        r=(t-phase)%period
        if r<span: return t
        return t+(period-r)
    def transitions(u,k):
        tt,en,ri,mask,stage,vused,last=unpack(k)
        res=[]
        for e in adj[u]:
            v=nidx[e[2]]
            d=depart(tt,e); arr=d+e[4]
            if arr>DL: continue
            en2=en+e[5]; ri2=ri+e[6]
            if en2>EB or ri2>RB: continue
            col=e[7]; mask2=mask|(1<<col)
            st2=stage
            if v==i15 and stage==0: st2=1
            if v==i32:
                if stage==1: st2=2
                else: continue
            fee=0 if last==4 else (CF if col!=last else 0)
            base=e[3]+fee
            ns=pack(arr,en2,ri2,mask2,st2,vused,col)
            res.append((v,base,ns,False,e))
            # voucher usable only if stage>=1 at origin (after visiting N15), color==PC, not used
            if vused==0 and stage>=1 and col==PC:
                ns2=pack(arr,en2,ri2,mask2,st2,1,col)
                res.append((v,max(0,e[3]-PD)+fee,ns2,True,e))
        return res
    # forward reachable state set
    states=[set() for _ in range(49)]
    s0=pack(0,0,0,0,0,0,4)
    states[0].add(s0)
    for u in range(49):
        if not adj[u]: continue
        for k in list(states[u]):
            for (v,delta,ns,used,e) in transitions(u,k):
                states[v].add(ns)
    print("total states",sum(len(s) for s in states))
    INF=10**9
    V=[{} for _ in range(49)]
    for u in range(48,-1,-1):
        if u==48:
            for k in states[48]:
                tt,en,ri,mask,stage,vused,last=unpack(k)
                V[48][k]= tt if (mask==15 and stage==2 and vused==1) else INF
            continue
        for k in states[u]:
            best=INF
            for (v,delta,ns,used,e) in transitions(u,k):
                val=V[v].get(ns,INF)
                if val>=INF: continue
                cand=delta*128+val
                if cand<best: best=cand
            V[u][k]=best
    v0=V[0][s0]
    E,T=divmod(v0,128)
    print("OPT toll",E,"arrival",T,"encoded",v0)
    # greedy lex node sequence
    F={s0}; cur=0; path=[0]
    while cur!=48:
        cand={}
        for k in F:
            vk=V[cur][k]
            if vk>=INF: continue
            for (v,delta,ns,used,e) in transitions(cur,k):
                vv=V[v].get(ns,INF)
                if vv>=INF: continue
                if delta*128+vv==vk:
                    cand.setdefault(v,set()).add(ns)
        vmin=min(cand)
        F=cand[vmin]; cur=vmin; path.append(vmin)
        if len(path)>60: raise RuntimeError("too long")
    node_seq=[nodes[i] for i in path]
    print("node seq",">".join(node_seq),"len",len(path))
    # second phase: fixed node sequence, find min voucher id among optimal (toll,arrival)
    # DP over positions
    dp={pack(0,0,0,0,0,0,4):(0,None)}  # key->(toll, voucherid or None) ; state includes time etc.
    for i in range(len(path)-1):
        u=path[i]; w=path[i+1]
        ndp={}
        for k,(toll,vid) in dp.items():
            for (v,delta,ns,used,e) in transitions(u,k):
                if v!=w: continue
                nvid=e[0] if used else vid
                nt=toll+delta
                cur_val=ndp.get(ns)
                if cur_val is None:
                    ndp[ns]=(nt,nvid)
                else:
                    ct,cvid=cur_val
                    if nt<ct or (nt==ct and (cvid is None or (nvid is not None and nvid<cvid))):
                        # careful comparing None
                        ndp[ns]=(nt,nvid)
        dp=ndp
        print("pos",i,"->",nodes[w],"states",len(dp))
    finals=[(toll,vid,unpack(k)[0],unpack(k)[3],unpack(k)[4],unpack(k)[5]) for k,(toll,vid) in dp.items() if unpack(k)[3]==15 and unpack(k)[4]==2 and unpack(k)[5]==1]
    opt=[f for f in finals if f[0]==E and f[2]==T]
    print("finals",len(finals),"optimal finals",len(opt))
    opt.sort(key=lambda x:(x[1],))
    print("voucher candidates:",opt[:5])
    vid=opt[0][1]
    ans=">".join(node_seq)+"|"+vid+"|"+str(E)+"|"+str(T)
    return ans,E,T,node_seq

if __name__=='__main__':
    byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs=lib.parse(lib.decrypt(byseq,9,'\n'.join(state['8']).encode(),b'PI'))
    net=json.loads(cs[0][1]['network.json'])
    ans,E,T,path=solve(net)
    print("ANSWER:",ans)
