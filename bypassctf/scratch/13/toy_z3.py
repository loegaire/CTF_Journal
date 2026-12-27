import sys, random, time
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import z3

def profile(z):
    return z + [z[i]*z[(i+1)%6] for i in range(6)] + [z[0]*z[2]*z[4]]

def gen(M, nfields, N, C, qs, seed=1):
    rng=random.Random(seed)
    H=[ [rng.randrange(-2,3) for _ in range(6)] for _ in range(M)]
    Hp=[profile(z) for z in H]
    K=13
    caps=[]
    for i,q in enumerate(qs):
        S=[[rng.randrange(q) for _ in range(C)] for _ in range(N)]
        E=[[rng.randrange(q) for _ in range(C)] for _ in range(K)]
        rows=[]
        for t in range(M):
            a=[rng.randrange(q) for _ in range(N)]
            g=rng.randrange(1,q)
            b=[(sum(a[k]*S[k][j] for k in range(N))+g*sum(Hp[t][l]*E[l][j] for l in range(K)))%q for j in range(C)]
            rows.append((t,g,a,b))
        caps.append((q,S,E,rows))
    return H,S,E,caps

def solve_toy(M=24, nf=2, N=2, C=2, qs=(101,103), timeout=60000):
    H,S,E,caps=gen(M,nf,N,C,qs)
    K=13
    # z_t as 6 vars each
    zvars=[[z3.Int(f'z_{t}_{k}') for k in range(6)] for t in range(M)]
    s=z3.Solver(); s.set('timeout', timeout)
    for t in range(M):
        for k in range(6):
            s.add(zvars[t][k] >= -2, zvars[t][k] <= 2)
    # z3 needs fixed domain for products? use ints bounded
    for i,(q,S,E,rows) in enumerate(caps):
        Svars=[[z3.Int(f'S_{i}_{k}_{j}') for j in range(C)] for k in range(N)]
        Evars=[[z3.Int(f'E_{i}_{l}_{j}') for j in range(C)] for l in range(K)]
        for k in range(N):
            for j in range(C): s.add(Svars[k][j]>=0, Svars[k][j]<q)
        for l in range(K):
            for j in range(C): s.add(Evars[l][j]>=0, Evars[l][j]<q)
        for (t,g,a,b) in rows:
            h=[zvars[t][k] for k in range(6)] + [zvars[t][k]*zvars[t][(k+1)%6] for k in range(6)] + [zvars[t][0]*zvars[t][2]*zvars[t][4]]
            for j in range(C):
                expr=z3.Sum([a[k]*Svars[k][j] for k in range(N)]) + g*z3.Sum([h[l]*Evars[l][j] for l in range(K)])
                s.add(expr % q == b[j])
    t0=time.time()
    r=s.check()
    print("M,nf,N,C",M,nf,N,C,"->",r,"time",time.time()-t0)
    if r==z3.sat:
        m=s.model()
        zrec=[[m.eval(zvars[t][k]).as_long() for k in range(6)] for t in range(M)]
        print("z match:", zrec==H)
    return r

if __name__=="__main__":
    solve_toy(M=24, nf=2, N=2, C=2, qs=(101,103), timeout=30000)
