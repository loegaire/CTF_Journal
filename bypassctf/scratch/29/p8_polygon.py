import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json
from chainlib import parse_record
plain=open('chunk5_plain.bin','rb').read()
title,arts=parse_record(5,plain)
obs=arts[0]['obs'][0]['json']
n=obs['vertices']; W=obs['diagonal_cost']
print("vertices",n, "W shape", len(W), len(W[0]))
# verify symmetric
print("symmetric:", all(W[i][j]==W[j][i] for i in range(n) for j in range(n)))
print("diag zero:", all(W[i][i]==0 for i in range(n)))
# standard interval DP for min triangulation
NEG=-1
from functools import lru_cache
INF=float('inf')
import numpy as np
dp=[[0]*n for _ in range(n)]
for length in range(2,n):
    for i in range(0,n-length):
        j=i+length
        best=INF
        for k in range(i+1,j):
            c=dp[i][k]+dp[k][j]
            if k>i+1: c+=W[i][k]
            if j>k+1: c+=W[k][j]
            if c<best: best=c
        dp[i][j]=best
OPT=dp[0][n-1]
print("OPT cost", OPT)

# face decomposition for forced noncrossing diagonals
import math
def faces_of(F):
    # graph edges: boundary + F
    adj={i:set() for i in range(n)}
    for i in range(n):
        j=(i+1)%n
        adj[i].add(j); adj[j].add(i)
    for (a,b) in F:
        adj[a].add(b); adj[b].add(a)
    # geometric positions
    pos={i:(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)) for i in range(n)}
    def ang(u,v):
        dx=pos[v][0]-pos[u][0]; dy=pos[v][1]-pos[u][1]
        return math.atan2(dy,dx)
    # sort neighbors by angle around each vertex
    nbr_sorted={u: sorted(adj[u], key=lambda v: ang(u,v)) for u in adj}
    # traverse directed edges; face on LEFT of u->v: at v, choose next neighbor after u in clockwise order? 
    # Standard: for the face on the left of directed edge u->v, the next edge is v->w where w is the neighbor of v immediately clockwise from u (angle decreasing), i.e., prev in CCW-sorted order.
    visited=set(); faces=[]
    for u in range(n):
        for v in adj[u]:
            if (u,v) in visited: continue
            face=[]; a,b=u,v
            while (a,b) not in visited:
                visited.add((a,b)); face.append(a)
                # at b, choose next w: the neighbor immediately before a in CCW order (clockwise next)
                lst=nbr_sorted[b]; idx=lst.index(a)
                # try immediate next CCW and prev; we'll decide orientation by area sign
                w=lst[(idx-1)%len(lst)]
                a,b=b,w
            faces.append(face)
    # compute signed area to identify interior faces (positive for CCW) -- outer face has opposite sign
    def area(face):
        s=0
        for i in range(len(face)):
            x1,y1=pos[face[i]]; x2,y2=pos[face[(i+1)%len(face)]]
            s+=x1*y2-x2*y1
        return s/2
    faces2=[(area(f), f) for f in faces]
    return faces2

def min_tri_cost_of_face(face):
    # face is cyclic list of original vertex indices; triangulate convex polygon with vertices in this cyclic order
    m=len(face)
    if m<3: return 0
    if m==3: return 0
    g=[[0]*m for _ in range(m)]
    for length in range(2,m):
        for i in range(0,m-length):
            j=i+length
            best=INF
            for k in range(i+1,j):
                c=g[i][k]+g[k][j]
                if k>i+1: c+=W[face[i]][face[k]]
                if j>k+1: c+=W[face[k]][face[j]]
                if c<best: best=c
            g[i][j]=best
    return g[0][m-1]

def min_cost_with(F, debug=False):
    faces=faces_of(F)
    # interior faces have positive area (CCW); outer face is negative (CW)
    interior=[f for a,f in faces if a>1e-9]
    if debug:
        print("faces areas:", [(round(a,3), len(f)) for a,f in faces])
    tot=sum(W[a][b] for a,b in F)
    for f in interior:
        tot+=min_tri_cost_of_face(f)
    return tot, interior

# test F empty
tot, interior = min_cost_with(set(), debug=True)
print("min_cost_with(empty) =", tot, "OPT", OPT, "MATCH" if tot==OPT else "MISMATCH")

# greedy lexicographic
cands=[(i,j) for i in range(n) for j in range(i+2,n) if not (i==0 and j==n-1)]
cands.sort()
def crosses(d1,d2):
    a,b=d1; c,d=d2
    return (a<c<b<d) or (c<a<d<b)
F=set()
for d in cands:
    if any(crosses(d,f) for f in F): continue
    F.add(d)
    tot,_=min_cost_with(F)
    if tot!=OPT:
        F.discard(d)
print("chosen diagonals:", len(F), "expected", n-3)
print("final cost check:", min_cost_with(F)[0], OPT)
ans=str(OPT)+"|"+",".join(f"{a}-{b}" for a,b in sorted(F))
print(ans[:300])
open('p8_polygon_ans.txt','w').write(ans)
