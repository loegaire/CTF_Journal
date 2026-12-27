import sys, json, itertools, zlib, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq39_fragments_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq39_parities_answer.txt').read().strip()
blocks=chain.get_seq(40,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
t=json.loads(fd['telegraph.json'])
pl=t['partial_lengths']; erased=t['erased_length_multiset']; tb=t['transmitted_bits']
wins=t['burst_windows']; blens=t['burst_lengths']; plen=t['plaintext_length']; crc_want=t['crc32']
N=len(tb); T=[int(c) for c in tb]
unknowns=[k for k,v in pl.items() if v is None]
print("unknowns",unknowns,"erased",erased)
# lane sizes and deinterleave mapping
sizes=[(N-l+3)//4 for l in range(4)]
print("lane sizes",sizes)
offs=[0]
for s in sizes: offs.append(offs[-1]+s)
print("offs",offs, offs[-1]==N)
# map transmitted pos -> raw index
pos2raw=[0]*N
for l in range(4):
    for j in range(sizes[l]):
        pos2raw[offs[l]+j]=4*j+l
print("map bijective:",sorted(pos2raw)==list(range(N)))
def build_codes(lens):
    items=sorted(lens.items(), key=lambda kv:(kv[1],ord(kv[0])))
    codes={}; code=0; cur=None
    for ch,L in items:
        if cur is None: cur=L
        elif L>cur: code <<= (L-cur); cur=L
        codes[ch]=(code,L)
        code+=1
    return codes
def decode(raw_bits, codes_by_len):
    # returns plaintext string or None
    out=[]; i=0; n=len(raw_bits)
    while i<n:
        v=0; found=None
        for L in range(1,9):
            if i+L>n: break
            v=(v<<1)|raw_bits[i+L-1]
            ch=codes_by_len.get((L,v))
            if ch is not None: found=(ch,L); break
        if found is None: return None
        ch,L=found; out.append(ch); i+=L
        if len(out)>plen: return None
    if len(out)!=plen: return None
    return "".join(out)
def preflip_options(win):
    a,b=win
    opts=[]
    for L in blens:
        for s in range(a, b-L+1):
            ps=list(range(s,s+L))
            opts.append((s,L,ps))
    return opts
O1=preflip_options(wins[0]); O2=preflip_options(wins[1])
print("options per window:",len(O1),len(O2))
# precompute raw-position flips for each option
R1=[(s,L,[pos2raw[p] for p in ps]) for s,L,ps in O1]
R2=[(s,L,[pos2raw[p] for p in ps]) for s,L,ps in O2]
sols=[]
cnt=0
for assign in itertools.permutations(erased):
    lens=dict(pl)
    for ch,L in zip(unknowns,assign): lens[ch]=L
    codes=build_codes(lens)
    # sanity: kraft check
    kraft=sum(2.0**(-L) for L in lens.values())
    if abs(kraft-1)>1e-9:
        print("assignment",assign,"kraft",kraft,"not 1 -> skip"); continue
    codes_by_len={}
    for ch,(code,L) in codes.items(): codes_by_len[(L,code)]=ch
    for s1,L1,rp1 in R1:
        for s2,L2,rp2 in R2:
            cnt+=1
            raw=[T[i] for i in range(N)]
            for rp in rp1: raw[rp]^=1
            for rp in rp2: raw[rp]^=1
            msg=decode(raw,codes_by_len)
            if msg is not None:
                if (zlib.crc32(msg.encode())&0xffffffff)==crc_want:
                    sols.append((assign,s1,L1,s2,L2,msg))
                    print("FOUND",assign,s1,L1,s2,L2,msg)
    print("done assign",assign,"tried",cnt, flush=True)
print("total sols",len(sols))
