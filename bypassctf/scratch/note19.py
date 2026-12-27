import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note19(note, verbose=False):
    pj=[e for e in note['evidence'] if e['name']=='parse.json'][0]['json']
    syms=pj['symbols']; terms=pj['terminals']
    leaf=pj['leaf_costs']; rules=pj['rules']; root=pj['root']
    n=len(terms)
    INF=float('inf')
    # dp[i][j][sym] = (cost, string) minimal
    dp={}
    for i in range(n):
        for j in range(i+1,n+1):
            for s in syms: dp[(i,j,s)]=(INF,None)
    for i,t in enumerate(terms):
        for s in syms:
            c=leaf[s][t]
            dp[(i,i+1,s)]=(c,f'{s}({t})')
    for length in range(2,n+1):
        for i in range(0,n-length+1):
            j=i+length
            for s in syms:
                dp[(i,j,s)]=(INF,None)
                for k in range(i+1,j):
                    for parent,L,R,cost in rules:
                        if parent!=s: continue
                    cl,sl=dp[(i,k,L)]
                    cr,sr=dp[(k,j,R)]
                    if cl==INF or cr==INF: continue
                    cand=(cl+cr+cost, f'{s}({sl},{sr})')
                    cur=dp[(i,j,s)]
                    if cand<cur: dp[(i,j,s)]=cand
    cost,tree=dp[(0,n,root)]
    if verbose: print('optimum cost:', cost)
    answer=f'{cost}|{tree}'
    return answer, cost
