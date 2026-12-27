import sys, json, zlib, hashlib
from collections import defaultdict, Counter
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note2(note, verbose=False):
    ct=[e['json'] for e in note['evidence'] if 'compound' in e['name']][0]
    rec=[e['json'] for e in note['evidence'] if 'recording' in e['name']][0]
    states=ct['states']; alpha=ct['input_symbols']; traces=ct['traces']
    n=len(states); A=len(alpha)
    sidx={s:i for i,s in enumerate(states)}; aidx={c:i for i,c in enumerate(alpha)}
    idxs={v:k for k,v in sidx.items()}; idxa={v:k for k,v in aidx.items()}

    # trusted outputs from trace starts
    out=[[None]*A for _ in range(n)]
    for t in traces:
        s=sidx[t['start']]; c=aidx[t['inputs'][0]]; o=t['outputs'][0]
        if out[s][c] is None: out[s][c]=o
        else: assert out[s][c]==o
    for s in range(n): assert len(set(out[s]))==A
    assert len({tuple(out[s]) for s in range(n)})==n
    src=defaultdict(set)  # byte -> set of states emitting it (with any input)
    for s in range(n):
        for c in range(A): src[out[s][c]].add(s)
    srcci=defaultdict(set)  # (byte, input) -> states
    for s in range(n):
        for c in range(A): srcci[(out[s][c],c)].add(s)

    nxt=[[None]*A for _ in range(n)]
    # position states per trace
    S=[[t['inputs'] for t in traces]]  # dummy
    cur=[sidx[t['start']] for t in traces]
    for k in range(5):  # trace lengths <=5
        # group traces by (cur_state, input at k)
        groups=defaultdict(list)
        for ti,t in enumerate(traces):
            if k>=len(t['inputs']): continue
            groups[(cur[ti], aidx[t['inputs'][k]])].append(ti)
        for (s,c),tis in groups.items():
            if nxt[s][c] is not None: continue
            votes=Counter()
            for ti in tis:
                t=traces[ti]
                if k+1<len(t['inputs']):
                    o=t['outputs'][k+1]; c2=aidx[t['inputs'][k+1]]
                    for x in srcci[(o,c2)] if (o,c2) in srcci else []:
                        votes[x]+=1
                else:
                    # this trace ends here: next state == t['end']
                    votes[sidx[t['end']]]+=3  # end states are trusted; weight higher
            if votes:
                x,cnt=votes.most_common(1)[0]
                total=sum(votes.values())
                if verbose and cnt< total*0.5: print(f'  weak vote for {idxs[s]}->{alpha[c]}: {votes}')
                nxt[s][c]=x
        # advance position states
        newcur=[]
        for ti,t in enumerate(traces):
            if k>=len(t['inputs']): newcur.append(None); continue
            s=cur[ti]; c=aidx[t['inputs'][k]]
            newcur.append(nxt[s][c] if nxt[s][c] is not None else None)
        cur=newcur
    pinned=sum(1 for s in range(n) for c in range(A) if nxt[s][c] is not None)
    if verbose: print('pinned nexts:', pinned,'/',n*A)
    return ct,rec,states,alpha,traces,out,nxt,sidx,aidx,src,srcci
