import sys, json, itertools, hashlib
from collections import Counter
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

def solve_note20(note, verbose=False):
    oj=[e for e in note['evidence'] if e['name']=='observations.json'][0]['json']
    assembly=oj['assembly']; traces=oj['traces']; program=oj['program']; term=oj['terminal']
    # 1) packing: physical[j] = logical[perm[j]] ^ mask[j]
    best=None
    for perm in itertools.permutations(range(4)):
        masks=[]
        for j in range(4):
            cnt=Counter(p[j]^l[perm[j]] for l,p in assembly)
            m,c=cnt.most_common(1)[0]
            masks.append(m)
        score=sum(1 for l,p in assembly if all(p[j]^l[perm[j]]==masks[j] for j in range(4)))
        if best is None or score>best[0]: best=(score,perm,masks)
    score,perm,masks=best
    if verbose: print('packing: perm',perm,'masks',masks,'clean',score,'/',len(assembly))
    pinv=[0]*4
    for j,k in enumerate(perm): pinv[k]=j
    def unpack(pb):
        rec=[pb[j]^masks[j] for j in range(4)]
        return [rec[pinv[k]] for k in range(4)]  # [op,a,b,c]
    # sanity: assembly roundtrip
    clean=sum(1 for l,p in assembly if unpack(p)==l)
    if verbose: print('roundtrip clean:', clean)
    # 2) opcode map from traces
    opbytes=sorted({ins[0] for t in traces for ins in [unpack(bytes(p)) for p in t[1]]} | {unpack(bytes(p))[0] for p in program})
    def rol8(v,n):
        n&=7
        return ((v<<n)|(v>>(8-n)))&0xFF if n else v
    def ror8(v,n):
        n&=7
        return ((v>>n)|(v<<(8-n)))&0xFF if n else v
    def op_apply(opname, regs,a,b,c):
        r=list(regs)
        if opname=='XOR3': r[a]=r[a]^r[b]^r[c]
        elif opname=='ADDSUB': r[a]=(r[a]+r[b]-r[c])&0xFF
        elif opname=='ROL': k=r[b]&7; r[a]=rol8(r[a],k)
        elif opname=='SWAP': r[a],r[b]=r[b],r[a]
        return r
    NAMES=['XOR3','ADDSUB','ROL','SWAP']
    INV={
     'XOR3': lambda regs,a,b,c: regs.__setitem__(a, regs[a]^regs[b]^regs[c]),
     'ADDSUB': lambda regs,a,b,c: regs.__setitem__(a, (regs[a]-regs[b]+regs[c])&0xFF),
     'ROL': None,  # handled specially
     'SWAP': lambda regs,a,b,c: regs.__setitem__(a, regs[b]) if False else None,
    }
    def inv_op(opname, regs,a,b,c):
        r=regs
        if opname=='XOR3': r[a]=r[a]^r[b]^r[c]
        elif opname=='ADDSUB': r[a]=(r[a]-r[b]+regs[c])&0xFF
        elif opname=='ROL':
            # forward: k = pre[b]&7 (b != a assumed); V' = rol(V,k)
            k=r[b]&7
            r[a]=ror8(r[a],k)
        elif opname=='SWAP': r[a],r[b]=r[b],r[a]
        return r
    # try all 24 mappings, verify on traces
    sol=None
    for mperm in itertools.permutations(NAMES):
        tm=dict(zip(opbytes,mperm))
        ok=True
        for init,instrs,fin in traces:
            r=list(init)
            for p in instrs:
                op,a,b,c=unpack(bytes(p))
                r=op_apply(tm[op],r,a,b,c)
            if r!=fin: ok=False; break
        if ok: sol=tm; break
    if sol is None: raise RuntimeError('no opcode map')
    if verbose: print('opcode map:', sol)
    # 3) invert program
    r=list(term)
    for p in reversed(program):
        op,a,b,c=unpack(bytes(p))
        inv_op(sol[op],r,a,b,c)
    # forward verify
    chk=list(r)
    for p in program:
        op,a,b,c=unpack(bytes(p))
        chk=op_apply(sol[op],chk,a,b,c)
    fwd = chk==term
    if verbose: print('forward verify:', fwd)
    ans=bytes(r).hex()
    assert hashlib.sha256(ans.encode()).hexdigest()==oj['answer_sha256'], 'sha mismatch'
    return ans
