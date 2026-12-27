import json, hashlib, hmac, struct, zlib, base64, itertools

BIN='/home/thinh/ctf/bypassctf/artifacts/files/48_Jackson_Gatekeeper.bin'
def load():
    raw=open(BIN,'rb').read()
    i=raw.find(b'{"magic"')
    data,_=json.JSONDecoder().raw_decode(raw[i:].decode('utf-8',errors='replace'))
    return data

def page_decrypt(nb, n, prev):
    page=nb['pages'][n-1]
    body=base64.b64decode(page['body'])
    key=hashlib.sha256(prev.encode()+bytes.fromhex(nb['salt'])).digest()
    ks=b''; c=0
    while len(ks)<len(body):
        ks+=hmac.new(key, struct.pack('>H',n)+struct.pack('>I',c), hashlib.sha256).digest(); c+=1
    txt=zlib.decompress(bytes(a^b for a,b in zip(body,ks))).decode()
    assert hashlib.sha256(txt.encode()).hexdigest()==page['sha256'], f'page {n} sha mismatch'
    return json.loads(txt)

def h2(s): return list(bytes.fromhex(s))
def b2h(b): return bytes(b).hex()

# ---------- shared bit ops ----------
def rotl8(v,n):
    n%=8
    return ((v<<n)|(v>>(8-n)))&0xFF if n else v
def rotr8(v,n):
    n%=8
    return ((v>>n)|(v<<(8-n)))&0xFF if n else v
def rotl16(v,n):
    n%=16
    return ((v<<n)|(v>>(16-n)))&0xFFFF if n else v
def rotr16(v,n):
    n%=16
    return ((v>>n)|(v<<(16-n)))&0xFFFF if n else v
def inv_odd(x): return pow(x,-1,256)

# ---------- NOTE 1: reversible register VM ----------
def _xor(r,a,b): r[a]^=b&0xFF
def _add(r,a,b): r[a]=(r[a]+b)&0xFF
def _rol(r,a,b): r[a]=rotl8(r[a],b)
def _swap(r,a,b): r[a],r[b]=r[b],r[a]
def _mix(r,a,b): r[a]=(r[a]+r[b])&0xFF
def _mul(r,a,b): r[a]=(r[a]*(b|1))&0xFF
def _xormix(r,a,b): r[a]^=r[b]
FWD1={'XOR':_xor,'ADD':_add,'ROL':_rol,'SWAP':_swap,'MIX':_mix,'MUL':_mul,'XORMIX':_xormix}
INV1={'XOR':_xor,'ADD':lambda r,a,b: r.__setitem__(a,(r[a]-b)&0xFF),
      'ROL':lambda r,a,b: r.__setitem__(a,rotr8(r[a],b)),'SWAP':_swap,
      'MIX':lambda r,a,b: r.__setitem__(a,(r[a]-r[b])&0xFF),
      'MUL':lambda r,a,b: r.__setitem__(a,(r[a]*inv_odd(b|1))&0xFF),'XORMIX':_xormix}

def run1(instrs, regs, opmap):
    r=list(regs)
    for op,a,b in instrs: FWD1[opmap[op]](r,a,b)
    return r

def solve_note1(note):
    cal=[e['json'] for e in note['evidence'] if e['name']=='calibration.json'][0]
    prog=[e['json'] for e in note['evidence'] if e['name']=='program.json'][0]
    traces=cal['compound_traces']
    opbytes=sorted({ins[0] for t in traces for ins in t['instructions']} | {ins[0] for ins in prog['instructions']})
    assert len(opbytes)==7, opbytes
    bef=[h2(t['before']) for t in traces]
    exp=[h2(t['exported_after']) for t in traces]
    nregs=len(bef[0])
    sol=None
    for perm in itertools.permutations(['XOR','ADD','ROL','SWAP','MIX','MUL','XORMIX']):
        opmap=dict(zip(opbytes,perm))
        cands=None; ok=True
        for bi,t in enumerate(traces):
            F=run1(t['instructions'], bef[bi], opmap)
            E=exp[bi]
            if sorted(F)!=sorted(E): ok=False; break
            sc={}
            for s in range(nregs):
                cs={i for i in range(nregs) if F[i]==E[s]}
                if not cs: ok=False; break
                sc[s]=cs
            if not ok: break
            if cands is None: cands=sc
            else:
                for s in range(nregs): cands[s]&=sc[s]
        if not ok or cands is None or any(len(v)==0 for v in cands.values()): continue
        order=sorted(range(nregs), key=lambda s: len(cands[s]))
        sigma={}
        def bt(k):
            if k==nregs: return True
            s=order[k]
            for i in cands[s]:
                if i not in sigma:
                    sigma[s]=i
                    if bt(k+1): return True
                    del sigma[s]
            return False
        if not bt(0): continue
        sol=(opmap, dict(sigma)); break
    if not sol: raise RuntimeError('note1 no solution')
    opmap, sigma = sol
    E=h2(prog['exported_terminal'])
    final=[None]*nregs
    for s in range(nregs): final[sigma[s]]=E[s]
    r=final
    for op,a,b in reversed(prog['instructions']): INV1[opmap[op]](r,a,b)
    init=b2h(r)
    F=run1(prog['instructions'], h2(init), opmap)
    assert all(F[sigma[s]]==E[s] for s in range(nregs)), 'forward check failed'
    slots=','.join(str(sigma[s]) for s in range(nregs))
    ops=','.join(f'{ob}:{opmap[ob]}' for ob in sorted(opbytes))
    return f'{init}|{slots}|{ops}'
