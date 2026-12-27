import sys,json,itertools,zlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

def split_options(L):
    return [(a,b,c) for a in (2,3,4) for b in (2,3,4) for c in (2,3,4) if a+b+c==L]

def solve_lex(lex, limit=1):
    exs=[(tuple(e['gloss']), e['encoded']) for e in lex['examples']]
    syms=lex['symbols']
    splits=[split_options(len(S)) for _,S in exs]
    # w: dict sym->str
    def consistent(w, ex_i, split):
        g,S=exs[ex_i]; a,b,c=split
        parts=(S[:a],S[a:a+b],S[a+b:])
        for sym,part in zip(g,parts):
            if sym in w and w[sym]!=part: return False
        return True
    def prefix_conflict(w):
        vals=list(w.items())
        for i in range(len(vals)):
            for j in range(len(vals)):
                if i==j: continue
                s1,v1=vals[i]; s2,v2=vals[j]
                if v1.startswith(v2) or v2.startswith(v1): return True
        return False
    nodes=[0]
    sols=[]
    def propagate(w):
        changed=True
        while changed:
            changed=False
            for i,(g,S) in enumerate(exs):
                cand=[sp for sp in splits[i] if consistent(w,i,sp)]
                if not cand: return None
                if len(cand)==1:
                    a,b,c=cand[0]; parts=(S[:a],S[a:a+b],S[a+b:])
                    for sym,part in zip(g,parts):
                        if sym not in w:
                            w[sym]=part; changed=True
                        elif w[sym]!=part:
                            return None
            if prefix_conflict(w): return None
        return w
    def cands(w,i):
        return [sp for sp in splits[i] if consistent(w,i,sp)]
    def dfs(w):
        nodes[0]+=1
        w=propagate(w)
        if w is None: return
        if len(w)==len(syms):
            # all assigned: verify all examples satisfied
            for i,(g,S) in enumerate(exs):
                if not consistent(w,i,cands(w,i)[0] if cands(w,i) else None): return
            sols.append(dict(w)); return
        # choose example with fewest candidates >1 and containing unassigned symbol
        best=None
        for i,(g,S) in enumerate(exs):
            cs=cands(w,i)
            if len(cs)<=1: continue
            if all(s in w for s in g): continue
            if best is None or len(cs)<best[0]: best=(len(cs),i,cs)
        if best is None:
            return
        _,i,cs=best
        g,S=exs[i]
        for sp in cs:
            a,b,c=sp; parts=(S[:a],S[a:a+b],S[a+b:])
            w2=dict(w); ok=True
            for sym,part in zip(g,parts):
                if sym in w2 and w2[sym]!=part: ok=False;break
                w2[sym]=part
            if not ok: continue
            dfs(w2)
    w0={}
    dfs(w0)
    return sols,nodes[0]

if __name__=='__main__':
    byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    cs=lib.parse(lib.decrypt(byseq,14,'\n'.join(state['13']).encode(),b'PI'))
    lex=json.loads(cs[0][1]['compound-lexicon.json'])
    sols,nodes=solve_lex(lex,limit=5)
    print("nodes",nodes,"solutions",len(sols))
    for w in sols[:5]:
        print(" ".join(f"{s}={w[s]}" for s in lex['symbols']))
