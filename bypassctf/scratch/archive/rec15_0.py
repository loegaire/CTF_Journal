import json, random
d=json.load(open('scratch/archive/folio15.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['modulus']; order=o['order']; traces=o['traces']; seed=o['terminal_seed']; fc=o['forecast_count']
print('p',p,'order',order,'traces',len(traces),'len',len(traces[0]),'seed',seed,'fc',fc)
def solvefl(A,b,p):
    N=len(A); M=[A[i][:]+[b[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
# all equations: for each trace, n=11..17 features [s[n-1..n-11]], rhs s[n]
eqs=[]
for ti,tr in enumerate(traces):
    for idx,n in enumerate(range(order, len(tr))):
        feats=[tr[n-k]%p for k in range(1,order+1)]
        eqs.append((ti,idx,feats,tr[n]%p))
print('total eqs',len(eqs))
def score_all(co):
    traces_match=[]
    for ti,tr in enumerate(traces):
        matches=[]
        for idx,n in enumerate(range(order,len(tr))):
            pred=sum(co[k-1]*tr[n-k] for k in range(1,order+1))%p
            matches.append(pred==tr[n]%p)
        traces_match.append(matches)
    return traces_match
random.seed(0)
found=None
for trial in range(20000):
    sel=random.sample(range(len(traces)),order)
    A=[[traces[t][order-k]%p for k in range(1,order+1)] for t in sel]
    bb=[traces[t][order]%p for t in sel]
    co=solvefl(A,bb,p)
    if co is None: continue
    # quick score on random subset of equations
    sample=random.sample(eqs,30)
    q=sum(1 for ti,idx,feats,rhs in sample if sum(co[k]*feats[k] for k in range(order))%p==rhs)
    if q<8: continue
    tm=score_all(co)
    total=sum(sum(m) for m in tm)
    # check prefix property: matches true then false? (matches for valid prefix = leading Trues)
    prefix_ok=True
    for m in tm:
        # find first False; after that all must be False
        if False in m:
            fi=m.index(False)
            if any(m[fi:]): prefix_ok=False; break
    print('trial',trial,'quick',q,'total matches',total,'prefix_ok',prefix_ok,'coef',co)
    if prefix_ok and total>50:
        found=co; break
print('found',found)
if found:
    co=found
    # verify prefix lengths
    tm=score_all(co)
    lens=[sum(m) for m in tm]
    print('match counts per trace',lens[:20],'... sum',sum(lens),'unique',sorted(set(lens)))
    # forecast 32 from terminal_seed
    seq=[v%p for v in seed]
    forecast=[]
    for _ in range(fc):
        nxt=sum(co[k-1]*seq[-k] for k in range(1,order+1))%p
        seq.append(nxt); forecast.append(nxt)
    ans=','.join(map(str,co))+'|'+','.join(map(str,forecast))
    print('ANSWER',ans)
    open('scratch/archive/rec15_0_answer.txt','w').write(ans)
