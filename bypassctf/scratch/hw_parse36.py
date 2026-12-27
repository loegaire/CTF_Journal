import re,json,base64,zlib,hmac,hashlib,struct
from collections import defaultdict

path='artifacts/files/36_Saint_Marys_Circuit.vcd'
text=open(path).read()
comments=re.findall(r'\$comment\s+(\S+)\s+(.*?)\s+\$end', text, re.S)
config=None; sealed=None
for tag,body in comments:
    if tag=='CONFIG9': config=json.loads(body)
    elif tag=='SEALED9': sealed=body.strip()

# parse VCD changes grouped by time
lines=text.splitlines()
ids={}; vals={}
defs=True
raw=[]; t=0
for ln in lines:
    ln=ln.strip()
    if not ln or ln.startswith('$'):
        continue
    if ln.startswith('#'):
        t=int(ln[1:]); continue
    if ln[0] in 'bB':
        v,i=ln[1:].split(); name=ids.get(i,i); vals[name]=v
        raw.append((t,name,v))
    else:
        v=ln[0]; i=ln[1:]; name=ids.get(i,i); vals[name]=v
        raw.append((t,name,v))

# Need definitions first, redo
ids={}
for ln in lines:
    if ln.startswith('$var'):
        p=ln.split(); ids[p[3]]=p[4]
raw=[]; t=0
for ln in lines:
    ln=ln.strip()
    if not ln or ln.startswith('$') or ln.startswith('#'):
        if ln.startswith('#'): t=int(ln[1:])
        continue
    if ln[0] in 'bB':
        v,i=ln[1:].split(); raw.append((t,ids[i],v))
    else:
        raw.append((t,ids[ln[1:]],ln[0]))

# group by time
events=[]; cur=None; ch={}
for t,name,v in raw:
    if t!=cur:
        if cur is not None: events.append((cur,ch))
        cur=t; ch={}
    ch[name]=v
if cur is not None: events.append((cur,ch))

state={'clk':'0','valid':'0','cal':'0','module':'0','index':'0','bus':'0'}
modcfg={m['module']:m for m in config['modules']}
samples=defaultdict(list) # module -> list (cal, index, bus)
edges_seen=0
for t,ch in events:
    oldclk=state['clk']
    state.update(ch)
    newclk=state['clk']
    edge=None
    if oldclk=='0' and newclk=='1': edge='rising'
    elif oldclk=='1' and newclk=='0': edge='falling'
    if edge:
        edges_seen+=1
        if state['valid']=='1':
            m=int(state['module'],2)
            if m in modcfg and modcfg[m]['active_edge']==edge:
                samples[m].append((int(state['cal']), int(state['index'],2), int(state['bus'],2)))
print('edges',edges_seen,'samples', {m:len(v) for m,v in sorted(samples.items())}, 'expected total',sum(1+mc['data_count'] for mc in config['modules']))

def hamming_decode(w):
    # w 12-bit logical
    bits=[(w>>i)&1 for i in range(12)]
    # parity checks positions 1-based
    checks=[(1,[0,2,4,6,8,10]), (2,[1,2,5,6,9,10]), (4,[3,4,5,6,11]), (8,[7,8,9,10,11])]
    syn=0
    for pv,idxs in checks:
        if sum(bits[i] for i in idxs)%2: syn+=pv
    if syn:
        if 1<=syn<=12:
            bits[syn-1]^=1
        else:
            print('bad syndrome',syn)
    data_pos=[2,4,5,6,8,9,10,11]
    val=0
    for k,pos in enumerate(data_pos):
        val |= bits[pos]<<k
    # verify syndrome after correction
    return val, syn

def gray_decode(g):
    s=g
    shift=1
    while (g>>shift):
        s ^= (g>>shift)
        shift+=1
    return s

token=b''
for m in sorted(modcfg):
    cfg=modcfg[m]
    sam=samples[m]
    tr=[(cal,idx,bus) for cal,idx,bus in sam if cal==1]
    data=[(cal,idx,bus) for cal,idx,bus in sam if cal==0]
    assert len(tr)==len(cfg['training_words']), (m,len(tr),len(cfg['training_words']))
    assert len(data)==cfg['data_count'], (m,len(data))
    # raw bus of logical zero is mask
    raw0=tr[0][2]
    mask=raw0
    # recover perm: for each k, logical 1<<k
    # first 13 training words are basis: 0 then 1<<0..1<<11
    perm={}
    for k in range(12):
        raw=tr[1+k][2]
        diff=raw ^ mask
        # should be single bit
        assert diff and (diff&(diff-1))==0, (m,k,bin(diff))
        p=diff.bit_length()-1
        perm[k]=p
    assert len(set(perm.values()))==12
    # verify other training words
    def wire(logical):
        out=mask
        # raw = permute(logical) ^ mask
        out=mask
        for k in range(12):
            if (logical>>k)&1:
                out ^= (1<<perm[k])
        return out
    for i,word in enumerate(cfg['training_words']):
        assert wire(word)==tr[i][2], (m,i,word,wire(word),tr[i][2])
    # decode data
    ordered=[]
    for cal,idx,bus in data:
        seq=gray_decode(idx)
        logical_idx=(seq-cfg['start_sequence'])%256
        ordered.append((logical_idx,bus))
    ordered.sort()
    prev=0; out=bytearray()
    for logical_idx,bus in ordered:
        w=wire(bus)  # wire is involution? actually raw = perm(logical)^mask; unwire = perm^-1(raw^mask). wire does perm, not inverse.
        # compute unwire properly:
        x=bus ^ mask
        logical=0
        for k in range(12):
            p=perm[k]
            if (x>>p)&1: logical |= 1<<k
        val,syn=hamming_decode(logical)
        orig=val^prev
        prev=orig
        out.append(orig)
    print('module',m,'idx',[x[0] for x in ordered], 'out',out.hex(),bytes(out))
    token+=bytes(out)
print('TOKEN',token.hex(),len(token))
# decrypt archive
arc=config['archive']
key=hashlib.sha256(token.hex().encode()).digest()
nonce=bytes.fromhex(arc['nonce'])
ct=base64.b64decode(sealed)
stream=b''; c=0
while len(stream)<len(ct):
    stream+=hmac.new(key,nonce+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
pt=bytes(a^b for a,b in zip(ct,stream))
try:
    dec=zlib.decompress(pt)
    print('inflated',len(dec), 'expected',arc['bytes'], 'sha',hashlib.sha256(dec).hexdigest(), 'expected',arc['sha256'])
    open('artifacts/extracted/36_archive','wb').write(dec)
except Exception as e:
    print('inflate fail',e, pt[:100])
