import sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/14')
import re, json, base64
from collections import defaultdict
import mosaic_solver as M

card,T=M.build()
thr=card['threshold']; N=card['size']; anchor=card['anchor']
sol=open('mosaic_answer.txt').read().strip().split(',')
grid={}
for i,entry in enumerate(sol):
    tid,k=entry.split(':'); k=int(k)
    grid[(i//N,i%N)]=(tid,k)
print("entries",len(sol),"unique tiles",len(set(t for t,_ in grid.values())))
def ndark(tid): return sum(1 for n in 'TRBL' if n in T[tid][0]['dark'])
# validate boundary/dark
ok=True
for (r,c),(tid,k) in grid.items():
    dk=T[tid][k]['dark']
    req=''
    if r==0: req+='T'
    if r==N-1: req+='B'
    if c==0: req+='L'
    if c==N-1: req+='R'
    if set(dk)!=set(req):
        print("dark req violation at",r,c,tid,k,dk,req); ok=False
# validate adjacency distances
maxd=0
for r in range(N):
    for c in range(N):
        tid,k=grid[(r,c)]
        if c<N-1:
            t2,k2=grid[(r,c+1)]
            d=M.dist(T[tid][k]['e']['R'],T[t2][k2]['e']['L'])
            maxd=max(maxd,d)
            if d>thr: print("H violation",r,c,d); ok=False
        if r<N-1:
            t2,k2=grid[(r+1,c)]
            d=M.dist(T[tid][k]['e']['B'],T[t2][k2]['e']['T'])
            maxd=max(maxd,d)
            if d>thr: print("V violation",r,c,d); ok=False
print("valid:",ok,"max edge distance",maxd,"thr",thr)
# uniqueness: count solutions
def count_solutions(limit=2):
    # positions row-major, candidates as in solver
    def req_sides(r,c):
        s=''
        if r==0: s+='T'
        if r==N-1: s+='B'
        if c==0: s+='L'
        if c==N-1: s+='R'
        return s
    candidates={}
    for r in range(N):
        for c in range(N):
            if (r,c)==(0,0): candidates[(r,c)]=[(anchor,0)]; continue
            lst=[]
            for tid in T:
                for k in range(4):
                    if set(T[tid][k]['dark'])==set(req_sides(r,c)):
                        lst.append((tid,k))
            candidates[(r,c)]=lst
    poslist=[(r,c) for r in range(N) for c in range(N)]
    grid2={}; used=set(); solutions=[]
    # precompute compat
    oriented=[(tid,k) for tid in T for k in range(4)]
    compR=defaultdict(set); compB=defaultdict(set)
    for a in oriented:
        for b in oriented:
            if a[0]==b[0]: continue
            if M.dist(T[a[0]][a[1]]['e']['R'],T[b[0]][b[1]]['e']['L'])<=thr: compR[a].add(b)
            if M.dist(T[a[0]][a[1]]['e']['B'],T[b[0]][b[1]]['e']['T'])<=thr: compB[a].add(b)
    def solve(idx):
        if len(solutions)>=limit: return
        if idx==len(poslist):
            solutions.append(dict(grid2)); return
        r,c=poslist[idx]
        for cand in candidates[(r,c)]:
            tid,k=cand
            if tid in used: continue
            if c>0 and cand not in compR[grid2[(r,c-1)]]: continue
            if r>0 and cand not in compB[grid2[(r-1,c)]]: continue
            grid2[(r,c)]=cand; used.add(tid)
            solve(idx+1)
            used.discard(tid); del grid2[(r,c)]
            if len(solutions)>=limit: return
    solve(0)
    return solutions
sols=count_solutions(2)
print("solutions found (limit 2):",len(sols))
