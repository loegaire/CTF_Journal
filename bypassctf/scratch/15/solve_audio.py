import sys, numpy as np, json, struct, zlib, itertools
from scipy.io import wavfile
from scipy import signal

path=sys.argv[1]
sr, x = wavfile.read(path)
L=x[:,0].astype(np.float64); R=x[:,1].astype(np.float64)
sig=(L-R)/2
N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
freqs=np.fft.rfftfreq(65536,1/sr)

def raw_class(c, half=240):
    a=max(0,c-half); b=min(N,c+half)
    seg=sig[a:b]
    sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),65536))
    ml=(freqs>550)&(freqs<1050); mh=(freqs>1050)&(freqs<1800)
    il=np.argmax(sp*ml); ih=np.argmax(sp*mh)
    return int(np.argmin(np.abs(FREQS[:4]-freqs[il])))*4 + int(np.argmin(np.abs(FREQS[4:]-freqs[ih])))

pilot_raw=[raw_class(240+k*615+307) for k in range(16)]
assert len(set(pilot_raw))==16
map_raw_to_val={r:i for i,r in enumerate(pilot_raw)}
print("pilot mapping raw->val:", {('%X'%k):'%X'%v for k,v in sorted(map_raw_to_val.items())})

burst_grids=[(10443,97),(64627,97),(118786,97),(172821,97),(226863,58),(259389,97),(313627,97),(367623,97)]

def hamming74_decode(cw):
    b=list(cw)
    syn=(b[0]^b[2]^b[4]^b[6]) + 2*(b[1]^b[2]^b[5]^b[6]) + 4*(b[3]^b[4]^b[5]^b[6])
    if syn!=0: b[syn-1]^=1
    return (b[2]<<3)|(b[4]<<2)|(b[5]<<1)|b[6], syn

def decode_payload(vals, nbytes):
    bits=[]
    for v in vals:
        for b in range(3,-1,-1): bits.append((v>>b)&1)
    nnib=2*nbytes
    bits=bits[:7*nnib]
    cols=[bits[c*nnib:(c+1)*nnib] for c in range(7)]
    nibs=[]; synd=[]
    for i in range(nnib):
        n,s=hamming74_decode([cols[c][i] for c in range(7)])
        nibs.append(n); synd.append(s)
    bs=bytes(((nibs[i]<<4)|nibs[i+1]) for i in range(0,len(nibs),2))
    return bs, synd

packets=[]
for bi,((b0,n),nb) in enumerate(zip(burst_grids,[25,25,25,25,14,25,25,25])):
    vals=[]
    for k in range(n):
        off=(k//2)*1107+(307 if k%2==0 else 861)
        vals.append(map_raw_to_val.get(raw_class(b0+off),-1))
    sync=''.join('%X'%v for v in vals[:6]); lh=''.join('%X'%v for v in vals[6:9])
    assert sync=='DABCA1', sync
    ln=int(lh,16); assert ln==nb, (lh,nb)
    bs,synd=decode_payload(vals[9:], nb)
    magic=bs[:2]; idx=bs[2]; total=bs[3]; scrc=struct.unpack('>I',bs[4:8])[0]
    dlen=bs[8]; data=bs[9:9+dlen]; crc=struct.unpack('>I',bs[9+dlen:13+dlen])[0]
    calc=zlib.crc32(bs[:-4]) & 0xffffffff
    print(f"burst {bi+1}: magic={magic} idx={idx} total={total} stream_crc={scrc:08x} len={dlen} data={data.hex()} crc={crc:08x} calc={calc:08x} {'OK' if crc==calc else 'BAD'} synd_errs={sum(1 for s in synd if s)}")
    packets.append(dict(magic=magic,idx=idx,total=total,stream_crc=scrc,dlen=dlen,data=data,crc=crc,crc_ok=(crc==calc),raw=bs))

print("\nAll packets pass CRC:", all(p['crc_ok'] for p in packets))
by_idx={}
for p in packets: by_idx.setdefault(p['idx'],[]).append(p)
print("indices:", {k:len(v) for k,v in sorted(by_idx.items())})
total=packets[0]['total']; scrc=packets[0]['stream_crc']
# try all combinations of duplicate choices
choices=[ by_idx[i] if i in by_idx else [None] for i in range(total) ]
print("choices per idx:", [len(c) if c[0] is not None else 0 for c in choices])
for combo in itertools.product(*choices):
    if any(c is None for c in combo): continue
    stream=b''.join(p['data'] for p in combo)
    calc=zlib.crc32(stream) & 0xffffffff
    ok = (calc==scrc)
    print("combo idxs", [p['idx'] for p in combo], "stream_len", len(stream), "crc32", f"{calc:08x}", "match" if ok else "")
    if ok:
        print("  stream hex:", stream.hex())
        try:
            d=zlib.decompress(stream)
            print("  INFLATED:", d)
        except Exception as e:
            print("  zlib fail:", e)
