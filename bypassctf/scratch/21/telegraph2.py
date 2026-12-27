import sys, json, itertools, zlib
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
sizes=[(N-l+3)//4 for l in range(4)]
offs=[0]
for s in sizes: offs.append(offs[-1]+s)
def build_codes(lens):
    items=sorted(lens.items(), key=lambda kv:(kv[1],ord(kv[0])))
    codes={}; code=0; cur=None
    for ch,L in items:
        if cur is None: cur=L
        elif L>cur: code <<= (L-cur); cur=L
        codes[ch]=(code,L); code+=1
    return codes
def decode(raw_bits, codes_by_len, strict=True):
    out=[]; i=0; n=len(raw_bits)
    while i<n and len(out)<plen:
        v=0; found=None
        for L in range(1,9):
            if i+L>n: break
            v=(v<<1)|raw_bits[i+L-1]
            ch=codes_by_len.get((L,v))
            if ch is not None: found=(ch,L); break
        if found is None: return None
        ch,L=found; out.append(ch); i+=L
    if len(out)!=plen: return None
    if strict and i!=n: return None
    return "".join(out)
def deinterleave(T, lens_order=[0,1,2,3]):
    # lanes in transmitted order lens_order; lane l content = sequence for positions i%4==l
    raw=[0]*N
    start=0
    for l in lens_order:
        sz=sizes[l]
        seg=T[start:start+sz]; start+=sz
        for j,b in enumerate(seg): raw[4*j+l]=b
    return raw
def run(burst_coord, strict, lane_order, tag):
    base={}
    for lorder in [lane_order]:
        raw0=deinterleave(T,lorder)
        for assign in itertools.permutations(erased):
            lens=dict(pl)
            for ch,L in zip(unknowns,assign): lens[ch]=L
            codes=build_codes(lens)
            cbl={(L,code):ch for ch,(code,L) in codes.items()}
            if burst_coord=='raw':
                # precompute raw-bit flips for options
                O1=[(s,L,list(range(s,s+L))) for s in range(wins[0][0],wins[0][1]) for L in blens if s+L<=wins[0][1]]
                O2=[(s,L,list(range(s,s+L))) for s in range(wins[1][0],wins[1][1]) for L in blens if s+L<=wins[1][1]]
                for s1,L1,rp1 in O1:
                    r1=raw0[:]
                    for p in rp1: r1[p]^=1
                    for s2,L2,rp2 in O2:
                        r=r1[:]
                        for p in rp2: r[p]^=1
                        msg=decode(r,cbl,strict)
                        if msg is not None and (zlib.crc32(msg.encode())&0xffffffff)==crc_want:
                            print("FOUND",tag,assign,s1,L1,s2,L2,msg); return True
            else:
                # transmitted coords: flip T then deinterleave
                O1=[(s,L,list(range(s,s+L))) for s in range(wins[0][0],wins[0][1]) for L in blens if s+L<=wins[0][1]]
                O2=[(s,L,list(range(s,s+L))) for s in range(wins[1][0],wins[1][1]) for L in blens if s+L<=wins[1][1]]
                for s1,L1,rp1 in O1:
                    T1=T[:]
                    for p in rp1: T1[p]^=1
                    for s2,L2,rp2 in O2:
                        T2=T1[:]
                        for p in rp2: T2[p]^=1
                        r=deinterleave(T2,lorder)
                        msg=decode(r,cbl,strict)
                        if msg is not None and (zlib.crc32(msg.encode())&0xffffffff)==crc_want:
                            print("FOUND",tag,assign,s1,L1,s2,L2,msg); return True
    return False
for burst_coord in ['transmitted','raw']:
    for strict in [True, False]:
        for lorder in [[0,1,2,3],[3,2,1,0]]:
            print("trying",burst_coord,strict,lorder, flush=True)
            ok=run(burst_coord,strict,lorder,f"{burst_coord},{strict},{lorder}")
            if ok: raise SystemExit
print("none found")
