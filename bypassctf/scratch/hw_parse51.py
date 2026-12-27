import re, json, base64, zlib, hmac, hashlib, struct, sys
from collections import defaultdict

path='artifacts/files/51_Emergency_Interlock.vcd'
text=open(path).read()
# extract comments
comments=re.findall(r'\$comment\s+(\S+)\s+(.*?)\s+\$end', text, re.S)
config=None; notes=None
for tag,body in comments:
    if tag=='CONTROL4': config=json.loads(body)
    elif tag=='NOTES4': notes=json.loads(base64.b64decode(body).decode())

# parse VCD
lines=text.splitlines()
ids={}
vals={}
in_defs=True
events=[]  # (time, changes dict)
t=0
sample=0
for ln in lines:
    ln=ln.strip()
    if not ln: continue
    if ln.startswith('$var'):
        parts=ln.split()
        width=int(parts[2]); i=parts[3]; name=parts[4]
        ids[i]=name; vals[name]='0'*width if width>1 else '0'
        continue
    if ln.startswith('$comment'):
        # comments may be single line (they are) or multiline; skip handling
        continue
    if ln.startswith('$'):
        continue
    if ln.startswith('#'):
        t=int(ln[1:]); continue
    # value change: b.... id or scalar
    if ln[0] in 'bB':
        v,i=ln[1:].split()
        vals[ids[i]]=v
    else:
        v=ln[0]; i=ln[1:]
        vals[ids[i]]=v
    # record full snapshot candidate? we need edge detect per raw line order; simpler process sequential
    events.append((t,ids.get(i,i),v))

# Better: group by time and detect clk transitions
grouped=[]
cur_t=None; changes={}
for t,name,v in events:
    if t!=cur_t:
        if cur_t is not None: grouped.append((cur_t,changes))
        cur_t=t; changes={}
    changes[name]=v
if cur_t is not None: grouped.append((cur_t,changes))

state={'clk':'0','valid':'0','reset':'0','cal':'0','module':'0000','line':'0'}
edges=[]
prev_clk='0'
for t,ch in grouped:
    oldclk=state['clk']
    state.update(ch)
    newclk=state['clk']
    if oldclk=='0' and newclk=='1':
        edges.append((t,'rising',dict(state)))
    elif oldclk=='1' and newclk=='0':
        edges.append((t,'falling',dict(state)))
print('total edges',len(edges))
# decode words per module
modules=config['modules']
modcfg={m['module']:m for m in modules}

words=defaultdict(list)  # module -> list of (kind, bits/phys)
active={} # module -> dict(startline, bits, cal, edge)

def getbits(word):
    # return list of physical values: start line then each captured bit
    return [word['start']] + word['caps']

for t,edge,st in edges:
    m=int(st['module'],2)
    if m not in modcfg: continue
    if edge != modcfg[m]['sampling_edge']: continue
    if st['reset']=='1':
        active[m]={'start':int(st['line']), 'caps':[], 'cal':st['cal']}
    elif st['valid']=='1' and st['reset']=='0' and m in active:
        active[m]['caps'].append(int(st['line']))
        if len(active[m]['caps'])==9:
            w=active[m]
            words[m].append((w['cal'], getbits(w)))
            del active[m]

print({m:len(words[m]) for m in words})
for m in sorted(words)[:2]:
    print('module',m, words[m][:5])

def parity_even(data_bits):
    return sum(data_bits)%2

# training inference
# For each module, find order (lsb/msb) and convention (toggles when logical bit == conv)
for m in sorted(words):
    cfg=modcfg[m]
    tr=words[m][:3]
    dataw=[w for w in words[m][3:]]
    assert all(w[0]=='1' for w in tr)
    found=[]
    for order in ['lsb','msb']:
        for conv in [0,1]:
            ok=True
            for cal,phys in tr:
                # logical 9 bits: 8 data + parity at index 8
                for tb in [cfg['training_bytes'][tr.index((cal,phys))]]:
                    data_bits=[(tb>>i)&1 for i in range(8)]
                    if order=='msb': data_bits=data_bits[::-1]
                    par=sum(data_bits)%2
                    logical=data_bits+[par]
                    # toggles array: phys[i]!=phys[i-1] for i=1..9
                    toggles=[1 if phys[i]!=phys[i-1] else 0 for i in range(1,10)]
                    expected=[1 if b==conv else 0 for b in logical]
                    if toggles!=expected:
                        ok=False; break
                if not ok: break
            if ok: found.append((order,conv))
    print('module',m,'found',found,'num data',len(dataw))
    if len(found)==1:
        order,conv=found[0]
        out=[]
        for cal,phys in dataw:
            assert cal=='0', cal
            toggles=[1 if phys[i]!=phys[i-1] else 0 for i in range(1,10)]
            logical=[conv if t==1 else 1-conv for t in toggles]
            data_bits=logical[:8]
            par=logical[8]
            # parity is even over data bits? check
            if sum(data_bits)%2 != par:
                print('parity mismatch module',m)
            val=0
            if order=='lsb':
                for i,b in enumerate(data_bits): val|=b<<i
            else:
                for i,b in enumerate(data_bits): val|=b<<(7-i)
            out.append(val)
        print('decoded',m,bytes(out).hex(),bytes(out))
        words[m+100]=out
