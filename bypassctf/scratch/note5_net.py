import sys, json, random
from fractions import Fraction
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note5(note, verbose=False):
    nj=[e for e in note['evidence'] if e['name']=='network.json'][0]['json']
    nodes=nj['nodes']; n=len(nodes)
    lc=nj['label_calibration']; tests=nj['probe_tests']; maxc=nj['max_corrupt_per_channel']
    # sigma via majority of permutation matches
    from collections import Counter
    maps=[]
    for p,o in lc:
        if sorted(p)!=sorted(o): continue
        pos={}
        for j,v in enumerate(p): pos.setdefault(v,[]).append(j)
        if any(len(pos.get(v,[]))!=1 for v in o): continue
        maps.append(tuple(next(iter(pos[v])) for v in o))
    cnt=Counter(maps)
    sigma=list(cnt.most_common(1)[0][0])
    assert cnt.most_common(1)[0][1]>=13
    # adjacency per slot via RANSAC
    P=[[Fraction(v) for v in t['probe']] for t in tests]
    M=[t['measured'] for t in tests]
    def solve25(rows_idx, target):
        A=[(list(P[k]), Fraction(M[k][target])) for k in rows_idx]
        piv=[]; r=0
        for col in range(n):
            pr=None
            for i in range(r,len(A)):
                if A[i][0][col]!=0: pr=i; break
            if pr is None: continue
            A[r],A[pr]=A[pr],A[r]
            pv=A[r][0][col]
            A[r]=([v/pv for v in A[r][0]], A[r][1]/pv)
            for i in range(r+1,len(A)):
                if A[i][0][col]!=0:
                    f=A[i][0][col]
                    A[i]=([a-f*b for a,b in zip(A[i][0],A[r][0])], A[i][1]-f*A[r][1])
            piv.append(col); r+=1
            if r==n: break
        if r<n: return None
        x=[Fraction(0)]*n
        for i,col in enumerate(piv): x[col]=A[i][1]
        return x
    random.seed(11)
    cols=[None]*n
    for s in range(n):
        got=None
        for attempt in range(60):
            idx=random.sample(range(len(tests)), n)
            x=solve25(idx, s)
            if x is None: continue
            if any(v.denominator!=1 for v in x): continue
            xi=[int(v) for v in x]
            if any(v not in (0,1) for v in xi): continue
            if xi[sigma[s]]!=0: continue  # no self-loop: vertex's own column zero at itself
            # count outliers
            bad=sum(1 for k in range(len(tests)) if sum(P[k][j]*xi[j] for j in range(n))!=M[k][s])
            if bad<=maxc:
                got=(xi,bad); break
        if got is None:
            if verbose: print(f'slot {s}: FAILED')
            return None
        cols[s]=got[0]
        if verbose: print(f'slot {s} (vertex {sigma[s]}): degree={sum(got[0])} outliers={got[1]}')
    # symmetrize check
    asym=[]
    for s in range(n):
        for j in range(n):
            if cols[s][j]!=cols[sigma.index(j) if False else 0]: pass
    # build adjacency in canonical form: A[v][u] from slot of v
    slotof={v:s for s,v in enumerate(sigma)}
    A=[[0]*n for _ in range(n)]
    for s in range(n):
        v=sigma[s]
        for j in range(n):
            A[v][j]=cols[s][j]
    asym=[(u,v) for u in range(n) for v in range(u+1,n) if A[u][v]!=A[v][u]]
    # verify all channels with symmetrized A
    ok=True
    for s in range(n):
        v=sigma[s]
        bad=sum(1 for k in range(len(tests)) if sum(tests[k]['probe'][j]*A[v][j] for j in range(n))!=M[k][s])
        if bad>maxc: ok=False; print(f'channel {s} bad={bad}')
    edges=[]
    for u in range(n):
        for v in range(u+1,n):
            if A[u][v]: edges.append(f'{nodes[u]}>{nodes[v]}')
    edges.sort()
    return nodes, sigma, A, edges, asym, ok
