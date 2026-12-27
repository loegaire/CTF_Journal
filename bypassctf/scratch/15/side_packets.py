import sys, numpy as np, json, struct, zlib, binascii
from scipy.io import wavfile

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
map_raw_to_val={r:i for i,r in enumerate(pilot_raw)}

# hardcode grid fits from side_decode: b0 per burst, startL True, n
burst_grids=[(10443,97),(64627,97),(118786,97),(172821,97),(226863,58),(259389,97),(313627,97),(367623,97)]

def hamming74_decode(cw):
    b=list(cw)
    syn=(b[0]^b[2]^b[4]^b[6]) + 2*(b[1]^b[2]^b[5]^b[6]) + 4*(b[3]^b[4]^b[5]^b[6])
    if syn!=0: b[syn-1]^=1
    return (b[2]<<3)|(b[4]<<2)|(b[5]<<1)|b[6], syn

def to_bits(vals, lsb_nibble=False):
    bits=[]
    for v in vals:
        rng=range(4) if lsb_nibble else range(3,-1,-1)
        for b in rng: bits.append((v>>b)&1)
    return bits

def decode_payload(vals, nbytes, col_major=True, pad_at_start=False, lsb_nibble=False, rev_cols=False):
    bits=to_bits(vals, lsb_nibble)
    nnib=2*nbytes
    nbits=7*nnib
    if pad_at_start: bits=bits[len(bits)-nbits:]
    else: bits=bits[:nbits]
    if col_major:
        cols=[]
        for c in range(7):
            if rev_cols: c=6-c
            cols.append(bits[c*nnib:(c+1)*nnib])
        nibs=[]
        for i in range(nnib):
            cw=[cols[c][i] for c in range(7)]
            nibs.append(hamming74_decode(cw))
        synd=[s for _,s in nibs]
        nibs=[n for n,_ in nibs]
    else:
        nibs=[]; synd=[]
        for i in range(nnib):
            cw=bits[i*7:(i+1)*7]
            n,s=hamming74_decode(cw); nibs.append(n); synd.append(s)
    bs=bytes(((nibs[i]<<4)|nibs[i+1]) for i in range(0,len(nibs),2))
    return bs, synd

all_pkts=[]
for bi,((b0,n),nb) in enumerate(zip(burst_grids,[25,25,25,25,14,25,25,25])):
    vals=[]
    for k in range(n):
        off=(k//2)*1107+(307 if k%2==0 else 861)  # startL=True
        rc=raw_class(b0+off)
        vals.append(map_raw_to_val.get(rc,-1))
    sync=''.join('%X'%v for v in vals[:6])
    length_hex=''.join('%X'%v for v in vals[6:9])
    payload=vals[9:]
    print(f"burst {bi+1}: sync={sync} len_hex={length_hex} n={n} payload_syms={len(payload)}")
    if sync!='DABCA1': print("  BAD SYNC")
    bs, synd = decode_payload(payload, nb, col_major=True, pad_at_start=False)
    print(f"  decoded {len(bs)} bytes, synd_nonzero={sum(1 for s in synd if s)}:")
    print("   ", bs.hex())
    print("   ", bs)
    all_pkts.append(bs)
