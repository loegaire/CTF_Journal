import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note18(note, verbose=False):
    lj=[e for e in note['evidence'] if e['name']=='loom.json'][0]['json']
    W=lj['width']
    cal=lj['calibration']; main_steps=lj['main_steps']
    term=lj['exported_terminal']
    mask=(1<<W)-1
    def F(b, rule):
        out=0
        for i in range(W):
            L=(b>>((i-1)%W))&1; C=(b>>i)&1; R=(b>>((i+1)%W))&1
            if (rule>>(4*L+2*C+R))&1: out|=1<<i
        return out
    def upd(a,b,rule):
        return b, (a^F(b,rule))&mask
    def rotl(val,r):
        # exported[i] = canonical[(i+r)%W]: new bit i = old bit (i+r)%W
        out=0
        for i in range(W):
            if (val>>((i+r)%W))&1: out|=1<<i
        return out
    for rule in range(256):
        for r in range(W):
            ok=True
            for exp in cal:
                a,b=exp['initial']
                for _ in range(exp['steps']):
                    a,b=upd(a,b,rule)
                if rotl(a,r)!=exp['exported'][0] or rotl(b,r)!=exp['exported'][1]:
                    ok=False; break
            if ok:
                if verbose: print(f'rule={rule} rotation={r} fits all {len(cal)} calibrations')
                # rewind main
                ea,eb=term
                a=0; b=0
                for i in range(W):
                    if (ea>>((i+r)%W))&1: a|=1<<i
                    if (eb>>((i+r)%W))&1: b|=1<<i
                for _ in range(main_steps):
                    # inverse: (A',B') = (B, A^F(B)) -> B_new=A', A_new=B'^F(B_new)
                    a,b = (b ^ F(a,rule))&mask, a
                if verbose: print('rewound initial:', a, b)
                return rule, r, a, b
    return None
