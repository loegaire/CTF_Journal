import json, numpy as np, time, sys
j=json.load(open('note16.json'))['evidence'][0]['json']
imp=np.array(j['impulses'],dtype=np.int64); N=len(imp)
readings=sorted(j['readings'],key=lambda r:r['tick'])
ticks=np.array([r['tick'] for r in readings]); sens=np.array([r['sensor'] for r in readings])
x0b=j['initial_x_bounds']; v0b=j['initial_v_bounds']; gains=j['gain_options']
grid=[]
for div in (12,48):
    for x0 in range(x0b[0],x0b[1]+1):
        for v0 in range(v0b[0],v0b[1]+1): grid.append((div,x0,v0))
n=len(grid)
divs=np.array([g[0] for g in grid],dtype=np.int64)
x0a=np.array([g[1] for g in grid],dtype=np.int64)
v0a=np.array([g[2] for g in grid],dtype=np.int64)
def fdiv(x,d,mode):
    if mode=='floor': return x//d
    if mode=='trunc': return np.trunc(x/d).astype(np.int64)
    if mode=='ceil': return -((-x)//d)
    if mode=='round': return np.rint(x/d).astype(np.int64)
def simulate(rule, divmode, si=1, sd=-1, sh=0):
    X=np.empty((n,N+1),dtype=np.int64); V=np.empty((n,N+1),dtype=np.int64)
    x=x0a.copy(); v=v0a.copy(); X[:,0]=x; V[:,0]=v
    for t in range(N):
        i=t+sh; im=si*imp[i] if 0<=i<N else 0
        qo=fdiv(x,divs,divmode)
        if rule=='R1': vn=v+im+sd*qo; xn=x+vn
        elif rule=='R2': xn=x+v; vn=v+im+sd*qo
        elif rule=='R3': xn=x+v; qn=fdiv(xn,divs,divmode); vn=v+im+sd*qn
        elif rule=='R4': qn=fdiv(x+v,divs,divmode); vn=v+im+sd*qn; xn=x+vn
        elif rule=='R5': vn=v+im; xn=x+vn; qn=fdiv(xn,divs,divmode); vn=vn+sd*qn
        elif rule=='R6': xn=x+v; qn=fdiv(xn,divs,divmode); vn=v+im+sd*qn; x=xn; v=vn; X[:,t+1]=x; V[:,t+1]=v; continue
        elif rule=='R7': qv=fdiv(v,divs,divmode); vn=v+im+sd*qv; xn=x+vn
        elif rule=='R8': xn=x+im+v+sd*qo; vn=v+im+sd*qo
        elif rule=='R9': vn=v+im+sd*qo; xn=x+v
        elif rule=='R10': vn=v+im; qn=fdiv(x+vn,divs,divmode); vn=vn+sd*qn; xn=x+vn
        else: raise ValueError
        x,v=xn,vn; X[:,t+1]=x; V[:,t+1]=v
    return X,V
def fastcheck(Z):
    # returns best (count, shift, gain, bias, stateidx)
    best=(0,None)
    T=Z.shape[1]
    for s in range(-8,9):
        idx=ticks+s
        if idx.min()<0 or idx.max()>=T: continue
        W=Z[:,idx]
        for g in gains:
            R=sens[None,:]-g*W
            Rs=np.sort(R,axis=1)
            run=np.ones(n,dtype=np.int64); maxrun=run.copy()
            maxval=Rs[:,0].copy()
            for j in range(1,Rs.shape[1]):
                same=Rs[:,j]==Rs[:,j-1]
                run=np.where(same,run+1,1)
                better=run>maxrun
                maxrun=np.where(better,run,maxrun)
                maxval=np.where(better,Rs[:,j],maxval)
            m=int(maxrun.max())
            if m>best[0]:
                rows=np.where(maxrun==m)[0]
                r=int(rows[0])
                best=(m,(s,int(g),int(maxval[r]),grid[r]))
    return best
if __name__=='__main__':
    t0=time.time(); gb=(0,None)
    for rule in ['R1','R2','R3','R4','R5','R6','R7','R8','R9','R10']:
      for dm in ['floor','trunc']:
        for si in (1,-1):
          for sd in (-1,1):
            for sh in (-1,0,1):
                X,V=simulate(rule,dm,si,sd,sh)
                b=fastcheck(X)
                if b[0]>gb[0]:
                    gb=(b[0],(rule,dm,si,sd,sh,b[1])); print('BEST',gb,flush=True)
                    if b[0]>=25: print('FOUND',gb,flush=True); sys.exit(0)
    print('DONE',gb,round(time.time()-t0,1))
