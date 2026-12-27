import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, hashlib, random
from collections import defaultdict
from chainlib import unseal, parse_record
plain = unseal(1, b'DISPATCH-BAB24261FF450D5F0081B4FD9ED84EE549AB4F0EDC23AD2F')
title, arts = parse_record(1, plain)
obs = arts[1]['obs'][0]['json']
cons = [tuple(c) for c in obs['constraints']]
target = obs['answer_sha256']
nodes = sorted(set(x for a,b,o in cons for x in (a,b)))
idx = {n:i for i,n in enumerate(nodes)}
N=len(nodes)

def score(pos):
    return sum(1 for a,b,o in cons if pos[idx[b]] - pos[idx[a]] == o)

rng = random.Random(12345)
best=(-1,None)
for it in range(20000):
    edges = cons[:]
    rng.shuffle(edges)
    par = list(range(N))
    def find(x):
        while par[x]!=x:
            par[x]=par[par[x]]; x=par[x]
        return x
    adj=defaultdict(list)
    tree_edges=[]
    for a,b,o in edges:
        ia,ib=idx[a],idx[b]
        ra,rb=find(ia),find(ib)
        if ra!=rb:
            par[ra]=rb
            adj[ia].append((ib,o))
            adj[ib].append((ia,-o))
            tree_edges.append((a,b,o))
    # BFS from node 0
    pos=[None]*N
    pos[0]=0
    from collections import deque
    dq=deque([0])
    while dq:
        u=dq.popleft()
        for v,delta in adj[u]:
            if pos[v] is None:
                pos[v]=pos[u]+delta
                dq.append(v)
    if any(p is None for p in pos): continue
    sc=score(pos)
    if sc>best[0]:
        best=(sc,pos)
        if sc>=83: break

sc,pos=best
print("best satisfied:", sc, "of", len(cons), "false:", len(cons)-sc)
order=sorted(range(N), key=lambda i: pos[i])
print("positions:")
for i in order: print(f"  {nodes[i]} {pos[i]}")
for sep in [",", ", ", " "]:
    ans=sep.join(nodes[i] for i in order)
    h=hashlib.sha256(ans.encode()).hexdigest()
    print(repr(sep), "sha match:", h==target, ans[:80])
    if h==target:
        open('p2_road_ans.txt','w').write(ans)
        print("TARGET MATCH!")
