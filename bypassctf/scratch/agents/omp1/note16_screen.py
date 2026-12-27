import json, numpy as np, time
from collections import Counter
j=json.load(open('note16.json'))['evidence'][0]['json']
imp=np.array(j['impulses'],dtype=np.int64); N=len(imp)
readings=sorted(j['readings'],key=lambda r:r['tick'])
ticks=np.array([r['tick'] for r in readings]); sens=np.array([r['sensor'] for r in readings])
x0b=j['initial_x_bounds']; v0b=j['initial_v_bounds']; gains=j['gain_options']
grid=[]
for div in (12,48):
    for x0 in range(x0b[0],x0b[1]+1):
        for v0 in range(v0b[0],v0b[1]+1):
            grid.append((div,x0,v0))
n=len(grid)
divs_arr=np.array([g[0] for g in grid],dtype=np.int64)
x0_arr=np.array([g[1] for g in grid],dtype=np.int64)
v0_arr=np.array([g[2] for g in grid],dtype=np.int64)

def fdiv(x,d,mode):
    if mode=='floor': return x//d
    if mode=='trunc': return np.trunc(x/d).astype(np.int64)
    if mode=='ceil': return -((-x)//d)
    if mode=='round': return np.rint(x/d).astype(np.int64)
    if mode=='symfloor': return np.sign(x)*(np.abs(x)//d)  # trunc-like

def simulate(rule, divmode, sign_imp=-1, sign_drag=-1, imp_shift=0, extra=0):
    X=np.empty((N+1+extra,n),dtype=np.int64); V=np.empty((N+1+extra,n),dtype=np.int64)
    x=x0_arr.copy(); v=v0_arr.copy(); X[0]=x; V[0]=v
    for t in range(N+extra):
        idx=t+imp_shift
        im = sign_imp*imp[idx] if 0<=idx<N else 0
        q_old = fdiv(x,divs_arr,divmode)
        if rule=='R1':
            vn = v + im + sign_drag*q_old
            xn = x + vn
        elif rule=='R2': # x += old v then v updated with imp, drag old x
            xn = x + v
            vn = v + im + sign_drag*q_old
        elif rule=='R3': # x += old v; v updated with imp and drag on new x
            xn = x + v
            qn = fdiv(xn,divs_arr,divmode)
            vn = v + im + sign_drag*qn
        elif rule=='R4': # v updated with drag old x, x += old v
            vn = v + im + sign_drag*q_old
            xn = x + v
        elif rule=='R5': # projected x+v for drag
            qp = fdiv(x+v,divs_arr,divmode)
            vn = v + im + sign_drag*qp
            xn = x + vn
        elif rule=='R6': # v+=imp; x+=v; drag new x from v
            vn = v + im
            xn = x + vn
            qn = fdiv(xn,divs_arr,divmode)
            vn = vn + sign_drag*qn
        elif rule=='R7': # v += imp - drag(new x after old v)
            xn = x + v
            qn = fdiv(xn,divs_arr,divmode)
            vn = v + im + sign_drag*qn
        elif rule=='R8': # x += v + imp - floor(old x/d); v same
            vn = v + im + sign_drag*q_old
            xn = x + vn + 0
        elif rule=='R9': # v_new = v + imp - floor(x/d); x_new = x + v_old
            vn = v + im + sign_drag*q_old
            xn = x + v
        else: raise ValueError(rule)
        x,v=xn,vn; X[t+1]=x; V[t+1]=v
    return X,V

def screen(Z, name):
    # Z: (rows states, time index)
    best=(0,None)
    nstates=Z.shape[0]
    for s in range(-8,9):
        idx=ticks+s
        if idx.min()<0 or idx.max()>=Z.shape[1]: continue
        W=Z[:,idx]  # (states,31)
        for g in gains:
            R=sens[None,:]-g*W
            Rs=np.sort(R,axis=1)
            # max run length per row
            eq=Rs[:,1:]==Rs[:,:-1]
            # compute run lengths via diff of indices
            # pad false
            eqp=np.concatenate([np.zeros((nstates,1),bool),eq,np.zeros((nstates,1),bool)],axis=1)
            d=np.diff(eqp.astype(np.int8),axis=1)
            starts=np.argwhere(d==1); ends=np.argwhere(d==-1)
            # runs per row
            runs={}
            for (row,st),(row2,en) in zip(starts,ends):
                assert row==row2
                L=en-st+1
                if L>runs.get(row,(0,0))[0]:
                    runs[row]=(L, Rs[row,st])
            if runs:
                row,(L,b)=max(runs.items(), key=lambda kv: kv[1][0])
                if L>best[0]:
                    best=(int(L),(s,int(g),int(b),grid[row]))
                    if L>=25:
                        print('HIT!!',name,'cnt',L,'shift',s,'gain',g,'bias',b,'state',grid[row],flush=True)
    return best

if __name__=='__main__':
    t0=time.time(); globalbest=(0,None)
    for rule in ['R1','R2','R3','R4','R5','R6','R7','R9']:
        for divmode in ['floor','trunc','ceil']:
            for sign_imp in (-1,1):
                for sign_drag in (-1,1):
                    for imp_shift in (-1,0,1):
                        X,V=simulate(rule,divmode,sign_imp,sign_drag,imp_shift)
                        for nm,Z in (('X',X),('V',V)):
                            b=screen(Z,f'{rule} {divmode} si={sign_imp} sd={sign_drag} sh={imp_shift} {nm}')
                            if b[0]>globalbest[0]:
                                globalbest=(b[0],(f'{rule} {divmode} si={sign_imp} sd={sign_drag} sh={imp_shift} {nm}',b[1]))
                                print('BEST',globalbest,flush=True)
    print('DONE',globalbest,round(time.time()-t0,1))
