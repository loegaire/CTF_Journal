import json, itertools
d=json.load(open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json'))
p=65539
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def ev(c,x,p):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
for si,s in enumerate(d['streams']):
    cal=s['calibration']; cols=[[r[k] for r in cal] for k in range(4)]
    names=['x','tag','y','export']
    print('='*30,'stream',si)
    # affine fits between all pairs of columns
    for a,b in itertools.combinations(range(4),2):
        best=(0,None,None)
        for i,j in itertools.combinations(range(13),2):
            if cols[a][i]==cols[a][j]: continue
            m=(cols[b][j]-cols[b][i])*pow((cols[a][j]-cols[a][i])%p,-1,p)%p
            c=(cols[b][i]-m*cols[a][i])%p
            good=[k for k in range(13) if (m*cols[a][k]+c)%p==cols[b][k]%p]
            if len(good)>best[0]: best=(len(good),(m,c),good)
        print(f'affine {names[a]}->{names[b]}: {best[0]} good {best[2]} params {best[1]}')
    # exhaustive degree-9 fits (10 points) for each ordered pair
    for a,b in itertools.permutations(range(4),2):
        best=(0,None,None)
        for sub in itertools.combinations(range(13),10):
            c=interp([(cols[a][i],cols[b][i]) for i in sub],p)
            if c is None: continue
            good=[i for i in range(13) if ev(c,cols[a][i],p)==cols[b][i]%p]
            if len(good)>best[0]: best=(len(good),sub,good)
        if best[0]>10:
            print(f'deg9 {names[a]}->{names[b]}: {best[0]} good {best[2]}')
