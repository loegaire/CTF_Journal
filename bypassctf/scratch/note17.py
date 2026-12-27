import sys, json, itertools, random
from collections import Counter
from fractions import Fraction
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note17(note, verbose=False):
    cj=[e for e in note['evidence'] if e['name']=='calibration.json'][0]['json']
    aj=[e for e in note['evidence'] if e['name']=='instrument-a.json'][0]['json']
    bj=[e for e in note['evidence'] if e['name']=='instrument-b.json'][0]['json']
    # permutation via majority
    sigs=[]
    for p in cj['feature_pairs']:
        can,sb=p['canonical'],p['sensor_b']
        if sorted(can)==sorted(sb):
            pos={v:i for i,v in enumerate(can)}
            sigs.append(tuple(pos[v] for v in sb))
    sigma=list(Counter(sigs).most_common(1)[0][0])
    # A RANSAC: find affine models (intercept + 8 coefs) fitting exactly nA - badA rows
    rowsA=aj['rows']; nA=len(rowsA); wantA=nA-aj['bad_count']
    def solve9(eqs):
        # eqs: list of (coeffs[9], rhs); returns unique solution or None
        M=[[Fraction(v) for v in c]+[Fraction(r)] for c,r in eqs]
        n=9; piv=[]; r=0
        for col in range(n):
            pr=None
            for i in range(r,len(M)):
                if M[i][col]!=0: pr=i; break
            if pr is None: continue
            M[r],M[pr]=M[pr],M[r]
            pv=M[r][col]
            M[r]=[v/pv for v in M[r]]
            for i in range(len(M)):
                if i!=r and M[i][col]!=0:
                    f=M[i][col]
                    M[i]=[a-f*b for a,b in zip(M[i],M[r])]
            piv.append(col); r+=1
            if r==n: break
        if r<n: return None
        for i in range(r,len(M)):
            if all(v==0 for v in M[i][:n]) and M[i][n]!=0: return None
        x=[Fraction(0)]*n
        for i,col in enumerate(piv): x[col]=M[i][n]
        return x
    def feats(f): return [1]+list(f)
    random.seed(5)
    models=[]
    seen=set()
    for attempt in range(4000):
        sample=random.sample(rowsA,9)
        eqs=[(feats(r['features']), r['reading']) for r in sample]
        sol=solve9(eqs)
        if sol is None: continue
        if any(v.denominator!=1 for v in sol): continue
        coefs=[int(v) for v in sol]
        if any(c<-27 or c>27 for c in coefs): continue
        key=tuple(coefs)
        if key in seen: continue
        seen.add(key)
        fit=sum(1 for r in rowsA if sum(c*f for c,f in zip(coefs,r['features']))+coefs[0]==r['reading'])
        if fit==wantA:
            models.append(coefs)
            if verbose: print('candidate model (fits %d A rows):'%fit, coefs)
        if len(models)>=4: break
    if not models: raise RuntimeError('no A model')
    # B + gain calibration discriminator
    q=cj['quantum']; gopts=cj['gain_options']; lo,hi=cj['bias_bounds']
    rowsB=bj['rows']; nB=len(rowsB); wantB=nB-bj['bad_count']
    gcal=cj['gain_calibration']; wantG=len(gcal)-cj['gain_faults']
    def canx(f): return [f[sigma[i]] for i in range(8)]  # canonical[i] = f[sigma[i]]
    best=None
    for coefs in models:
        S=sum(coefs[1:])
        for g in gopts:
            for bias in range(lo,hi+1):
                fitB=sum(1 for r in rowsB if ((g*(sum(c*f for c,f in zip(coefs[1:],canx(r['features'])))+coefs[0])+bias)//q)*q==r['reading'])
                if fitB!=wantB: continue
                fitG=0
                for r in gcal:
                    # try level as all-features vector
                    val=sum(coefs[1:])*r['level']+coefs[0]
                    if ((g*val+bias)//q)*q==r['reading']: fitG+=1
                if verbose: print(f'model {coefs} gain {g} bias {bias}: B fits {fitB}/{wantB}, G fits {fitG}/{wantG}')
                if fitG==wantG:
                    best=(coefs,g,bias)
                    break
            if best: break
        if best: break
    if not best: raise RuntimeError('no (gain,bias) discriminator match')
    coefs,g,bias=best
    # rejected IDs
    rejA=[r['id'] for r in rowsA if sum(c*f for c,f in zip(coefs,r['features']))+coefs[0]!=r['reading']]
    rejB=[r['id'] for r in rowsB if ((g*(sum(c*f for c,f in zip(coefs[1:],canx(r['features'])))+coefs[0])+bias)//q)*q!=r['reading']]
    rejected=sorted(rejA+rejB)
    answer=','.join(map(str,coefs))+'|'+','.join(map(str,sigma))+'|'+f'{g},{bias}'+'|'+','.join(rejected)
    return answer, dict(coefs=coefs,sigma=sigma,g=g,bias=bias,nA=len(rejA),nB=len(rejB))
