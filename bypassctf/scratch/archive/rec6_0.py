import json, itertools, zlib
d=json.load(open('scratch/archive/folio06.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
pl=o['partial_lengths']; missing=sorted([k for k,v in pl.items() if v is None])
erased=sorted(o['erased_length_multiset'])
T=[int(b) for b in o['transmitted_bits']]; L=len(T)
lanes=o['lanes']; windows=o['burst_windows']; plen=o['plaintext_length']; target_crc=o['crc32']
print('missing chars',missing,'erased lens',erased,'Tlen',L,'plen',plen,'crc',target_crc)
# lane lengths
lane_lengths=[(L - l + lanes -1)//lanes for l in range(lanes)]  # positions l, l+4...
print('lane_lengths',lane_lengths, 'sum',sum(lane_lengths))
# extract lanes from T by concatenation
lanes_bits=[]; pos=0
for ll in lane_lengths:
    lanes_bits.append(T[pos:pos+ll]); pos+=ll
assert pos==L
def deinterleave(Tbits):
    # rebuild original bitstream B: B[4*k+l] = lane_l[k]
    lanes_bits=[]; pos=0
    for ll in lane_lengths:
        lanes_bits.append(Tbits[pos:pos+ll]); pos+=ll
    B=[0]*L
    for l,lb in enumerate(lanes_bits):
        for k,b in enumerate(lb):
            idx=lanes*k+l
            if idx<L: B[idx]=b
    return B
def build_codes(lengths):
    syms=sorted(lengths.keys(), key=lambda ch:(lengths[ch], ord(ch)))
    codes={}; table={}
    code=0; prev=lengths[syms[0]]
    for i,ch in enumerate(syms):
        Ln=lengths[ch]
        if i>0:
            code=(code+1) << (Ln - prev)
        # first code value zero: initial code=0 and length prev; works
        codes[ch]=(code,Ln)
        table.setdefault(Ln,{})[code]=ch
        prev=Ln
    return codes,table
def decode_bits(B,table,maxlen=10):
    out=[]; code=0; clen=0
    for b in B:
        code=(code<<1)|b; clen+=1
        if clen>maxlen: return None
        t=table.get(clen)
        if t is not None and code in t:
            out.append(t[code]); code=0; clen=0
    if clen!=0: return None  # padding/leftover
    return ''.join(out)
# candidates per window
def burst_candidates(win):
    a,b=win; res=[]
    for ln in (2,3,4):
        for s in range(a, b-ln+1):
            res.append((s,ln))
    return res
cands=[burst_candidates(w) for w in windows]
print('cand counts',[len(x) for x in cands])
# precompute perm assignments
found=[]
for perm in itertools.permutations(erased):
    lengths=dict((k,v) for k,v in pl.items() if v is not None)
    for ch,ln in zip(missing,perm): lengths[ch]=ln
    if sum(1 for _ in [0])==0: pass
    codes,table=build_codes(lengths)
    for (s1,l1) in cands[0]:
        for (s2,l2) in cands[1]:
            Tt=T[:]
            for i in range(s1,s1+l1): Tt[i]^=1
            for i in range(s2,s2+l2): Tt[i]^=1
            B=deinterleave(Tt)
            msg=decode_bits(B,table)
            if msg is None or len(msg)!=plen: continue
            crc=zlib.crc32(msg.encode())&0xffffffff
            if crc==target_crc:
                print('FOUND',perm,(s1,l1),(s2,l2),'msg',msg,'crc',crc)
                found.append((msg,(s1,l1),(s2,l2),{ch:lengths[ch] for ch in missing}))
    if found: break
print('total found',len(found))
if found:
    msg,(s1,l1),(s2,l2),ml=found[0]
    miss_str=','.join(f'{ch}:{ml[ch]}' for ch in missing)
    ans=f"{msg}|{s1}:{l1},{s2}:{l2}|{miss_str}"
    print('ANSWER',ans)
    open('scratch/archive/rec6_0_answer.txt','w').write(ans)
