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
def fastcheck(Z):
    best=(0,None); T=Z.shape[1]
    for s in range(-8,9):
        idx=ticks+s
        if idx.min()<0 or idx.max()>=T: continue
        W=Z[:,idx]
        for g in gains:
            R=sens[None,:]-g*W
            Rs=np.sort(R,axis=1)
            run=np.ones(n,dtype=np.int64); maxrun=run.copy(); maxval=Rs[:,0].copy()
            for j in range(1,Rs.shape[1]):
                same=Rs[:,j]==Rs[:,j-1]
                run=np.where(same,run+1,1)
                better=run>maxrun
                maxrun=np.where(better,run,maxrun); maxval=np.where(better,Rs[:,j],maxval)
            m=int(maxrun.max())
            if m>best[0]:
                r=int(np.where(maxrun==m)[0][0]); best=(m,(s,int(g),int(maxval[r]),grid[r]))
    return best
t0=time.time(); gb=(0,None)
for sh in range(-20,21):
    seq=np.array([imp[t+sh] if 0<=t+sh<N else 0 for t in range(N)],dtype=np.int64)
    X=np.empty((n,N+1),dtype=np.int64); V=np.empty((n,N+1),dtype=np.int64)
    x=x0a.copy(); v=v0a.copy(); X[:,0]=x; V[:,0]=v
    for t in range(N):
        v=v+seq[t]-(x//divs); x=x+v; X[:,t+1]=x; V[:,t+1]=v
    for nm,Z in (('X',X),('V',V)):
        b=fastcheck(Z)
        if b[0]>gb[0] or b[0]>=20:
            gb=(b[0],(sh,nm,b[1])); print('BEST',gb,flush=True)
print('DONE',gb,round(time.time()-t0,1),flush=True)
