import json, hashlib, hmac, struct, zlib, base64, sys

raw = open('/home/thinh/ctf/bypassctf/artifacts/files/48_Jackson_Gatekeeper.bin','rb').read()
i = raw.find(b'{"magic"')
data,_ = json.JSONDecoder().raw_decode(raw[i:].decode('utf-8',errors='replace'))
M = 0xFFFF

# ---- op semantics (all mod 65536, stack bottom->top, pc in words) ----
def rotl16(v,n):
    n %= 16
    return ((v<<n)|(v>>(16-n)))&M if n else v
def rotr16(v,n):
    n %= 16
    return ((v>>n)|(v<<(16-n)))&M if n else v

def apply(op, arg, stack, regs, pc):
    """returns new (stack,regs,pc). JNZ handled specially."""
    st = list(stack); rg = list(regs)
    if op=='PUSH': st.append(arg&M)
    elif op=='LOAD': st.append(rg[arg%8])
    elif op=='SAVE':
        if not st: return None
        rg[arg%8]=st.pop()
    elif op in ('ADD','SUB','XOR','AND','OR','MUL'):
        if len(st)<2: return None
        b=st.pop(); a=st.pop()
        v={'ADD':a+b,'SUB':a-b,'XOR':a^b,'AND':a&b,'OR':a|b,'MUL':a*b}[op]&M
        st.append(v)
    elif op=='ROT':
        if not st: return None
        st[-1]=rotl16(st[-1], arg%16)
    elif op=='DUP':
        if not st: return None
        st.append(st[-1])
    elif op=='SWAP':
        if len(st)<2: return None
        st[-1],st[-2]=st[-2],st[-1]
    elif op=='DROP':
        if not st: return None
        st.pop()
    elif op=='NEG':
        if not st: return None
        st[-1]=(-st[-1])&M
    elif op=='SELECT':
        if len(st)<3: return None
        c=st.pop(); b=st.pop(); a=st.pop()
        st.append(a if c else b)
    elif op=='JNZ':
        if not st: return None
        c=st.pop()
        pc = arg if c else pc+1
        return st,rg,pc
    else:
        return None
    return st,rg,pc+1

OPS=list(data['possible_operations'].keys())
print('ops:',len(OPS))

# ---- infer per-module permutation from calibration ----
mappings={}
for mod in data['modules']:
    mid=mod['module']; mapping={}
    ok=True
    for cal in mod['calibration']:
        ob,arg=cal['word']
        before=cal['before']; after=cal['after']
        cands=[]
        for op in OPS:
            r=apply(op,arg,before[0],before[1],before[2])
            if r and list(r[0])==after[0] and list(r[1])==after[1] and r[2]==after[2]:
                cands.append(op)
        if len(cands)!=1:
            print(f'module {mid} word {ob} ambiguous/fail: {cands}'); ok=False; break
        op=cands[0]
        if ob in mapping and mapping[ob]!=op:
            print(f'module {mid} word {ob} conflict {mapping[ob]} vs {op}'); ok=False; break
        mapping[ob]=op
    used=set(mapping.values())
    print(f'module {mid}: {len(mapping)} opcodes mapped, ops covered {len(used)}/16, ok={ok}')
    if len(used)!=len(mapping):
        print('  NOT injective:', mapping)
    mappings[mid]=mapping if ok else None

# ---- decode notebook info ----
notebook=data['notebook']
salt=bytes.fromhex(notebook['salt'])
pages=notebook['pages']
print('pages:', len(pages), 'rule:', notebook['rule'][:200])

# ---- run programs ----
pb=raw[i+215872:]  # program bytes after JSON
print('program bytes len:', len(pb))

def get_word(off, w):
    b=pb[off+3*w:off+3*w+3]
    return b[0], b[1]|(b[2]<<8)

def run_program(off, words, init_stack, init_regs, mapping, max_steps=1000000):
    stack=list(init_stack); regs=list(init_regs); pc=0
    steps=0
    while 0<=pc<words:
        ob,arg=get_word(off,pc)
        op=mapping.get(ob)
        if op is None:
            print('  unknown opcode',ob,'at pc',pc); return None
        r=apply(op,arg,stack,regs,pc)
        if r is None:
            print('  op fail',op,'at pc',pc); return None
        stack,regs,pc=r
        steps+=1
        if steps>max_steps: print('  runaway'); return None
    return stack,regs,pc

triples=[]
for mod in data['modules']:
    mid=mod['module']; mapping=mappings[mid]
    if mapping is None: print('module',mid,'no mapping'); break
    for pr in mod['programs']:
        off=pr['offset']  # byte offset? words 120 -> 360 bytes spacing
        r=run_program(off, pr['words'], pr['initial_stack'], pr['initial_registers'], mapping)
        if r is None: print(f'  prog off {off} FAILED'); triples=None; break
        st,rg,pc=r
        triples.append([st,rg,pc])
        print(f'module {mid} prog off {off}: pc_end={pc} stack_len={len(st)}')
    if triples is None: break

if triples:
    token_json=json.dumps(triples,separators=(',',':'))
    token=hashlib.sha256(token_json.encode('ascii')).hexdigest()
    print('TOKEN:', token)
    # ---- notebook chain ----
    prev=token
    for n,page in enumerate(pages,1):
        body=base64.b64decode(page['body'])
        key=hashlib.sha256(prev.encode()+salt).digest()
        ks=b''
        c=0
        while len(ks)<len(body):
            ks+=hmac.new(key, struct.pack('>H',n)+struct.pack('>I',c), hashlib.sha256).digest()
            c+=1
        pt=zlib.decompress(bytes(a^b for a,b in zip(body,ks)))
        assert hashlib.sha256(pt).hexdigest()==page['sha256'], f'page {n} sha mismatch'
        txt=pt.decode()
        print(f'--- page {n} ---')
        print(txt[:400])
        prev=None
        # find the answer: look for explicit marker or last line
        import re
        m=re.search(r'answer[:\s]*([^\s"}]+)', txt, re.I)
        if n==len(pages):
            print('FLAG PAGE ^^^')
            break
        if m: prev=m.group(1)
        else:
            # last non-empty line
            lines=[l.strip() for l in txt.splitlines() if l.strip()]
            prev=lines[-1]
        print('next prev:', prev[:80])
