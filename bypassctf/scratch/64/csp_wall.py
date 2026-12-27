#!/usr/bin/env python3
import json, sys
from collections import defaultdict
SCR='/home/thinh/ctf/bypassctf/scratch/64'
t=json.load(open(f'{SCR}/seams_table.json'))

# options per tile: all rows (nm, pi, seams=[N,E,S,W])
opts={}
for k,v in t.items():
    r,c=map(int,k.split(','))
    lst=[]
    for u in v['all']:
        N,E,S,W=u['seams']
        if r==0 and N!=0: continue
        if r==9 and S!=0: continue
        if c==0 and W!=0: continue
        if c==9 and E!=0: continue
        # dedupe by (seams, nm, pi)
        lst.append(u)
    opts[(r,c)]=lst
    if not lst:
        print('NO OPTIONS', k, [u['seams'] for u in v['all']])

# Dedupe by seam tuple for CSP, keep representative (all nm/pi variants later)
def uniq_seams(lst):
    d={}
    for u in lst:
        d.setdefault(tuple(u['seams']), []).append(u)
    return d

U={k:uniq_seams(v) for k,v in opts.items()}
# AC-3 style propagation
domains={k:set(U[k].keys()) for k in U}
changed=True
it=0
while changed:
    changed=False; it+=1
    for r in range(10):
        for c in range(10):
            k=(r,c)
            if not domains[k]: print('EMPTY',k); sys.exit()
            for key in list(domains[k]):
                N,E,S,W=key
                ok=True
                for (dr,dc,me,them,idx) in [(-1,0,S,N,0),(1,0,N,S,0),(0,-1,E,W,1),(0,1,W,E,1)]:
                    rr,cc=r+dr,c+dc
                    if 0<=rr<10 and 0<=cc<10:
                        nk=(rr,cc)
                        if not any((k2[idx]==them) for k2 in domains[nk]):
                            ok=False; break
                if not ok:
                    domains[k].discard(key); changed=True
print('after AC3 iterations',it,'domain sizes', sorted(set(len(v) for v in domains.values())))
print('total combos', sum(len(v) for v in domains.values()), 'tiles with >1', sum(1 for v in domains.values() if len(v)>1))
for r in range(10):
    print(' '.join(f'{len(domains[(r,c)])}' for c in range(10)))

# backtracking
order=sorted(domains, key=lambda k:(len(domains[k]),k))
sols=[]
assign={}
def bt(i):
    if len(sols)>=5: return
    if i==len(order):
        sols.append(dict(assign)); return
    k=order[i]; r,c=k
    for key in sorted(domains[k]):
        N,E,S,W=key
        if (r-1,c) in assign and assign[(r-1,c)][2]!=N: continue
        if (r,c-1) in assign and assign[(r,c-1)][1]!=W: continue
        if (r+1,c) in assign and assign[(r+1,c)][0]!=S: continue
        if (r,c+1) in assign and assign[(r,c+1)][3]!=E: continue
        assign[k]=key
        bt(i+1)
        del assign[k]
        if len(sols)>=5: return
bt(0)
print('solutions found (cap5):',len(sols))
if sols:
    s=sols[0]
    for r in range(10):
        print(' '.join(str(s[(r,c)]) for c in range(10)))
json.dump([{f'{r},{c}':list(s[(r,c)]) for r,c in [(r,c) for r in range(10) for c in range(10)]} for s in sols], open(f'{SCR}/wall_csp.json','w'))
