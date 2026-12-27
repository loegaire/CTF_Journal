import sys, json, zlib, struct
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
import numpy as np
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq21_lattice_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq21_mosaic_answer.txt').read().strip()
blocks=chain.get_seq(22,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
recv=json.loads(fd['receiver.json'])
sync=recv['sync']; codes=recv['chip_candidates']
cl=np.frombuffer(fd['capture.i16'],dtype='<i2').astype(np.float64)
L=len(cl)
ps=np.concatenate([[0.0],np.cumsum(cl)])
def wmean(a,b):
    assert 0<=a<b<=L,(a,b,L)
    return (ps[b]-ps[a])/(b-a)
def chip_start(c): return 3*c + c//19
def chip_len(c): return 3 + (1 if (c+1)%19==0 else 0)
def despread_bits(s0, code, pol, nbits):
    out=[]
    for t in range(nbits):
        base=16*31 + 31*t
        acc=0.0
        for j in range(31):
            c=base+j
            a=s0+chip_start(c); b=a+chip_len(c)
            acc+=wmean(a,b)*code[j]
        v=acc*pol
        out.append(1 if v>0 else 0)
    return out
def ham_decode(cw7):
    # positions 1..7 bits b[0..6]
    b=list(cw7)
    s0=b[0]^b[2]^b[4]^b[6]
    s1=b[1]^b[2]^b[5]^b[6]
    s2=b[3]^b[4]^b[5]^b[6]
    idx=s0+2*s1+4*s2
    corrected=False
    if idx!=0:
        b[idx-1]^=1; corrected=True
    d=[b[2],b[4],b[5],b[6]]
    nib=(d[0]<<3)|(d[1]<<2)|(d[2]<<1)|d[3]
    return nib, corrected, (s0,s1,s2,idx)
def decode_frame(s0, code_idx, pol):
    code=codes[code_idx]
    bits=despread_bits(s0,code,pol,504)
    # deinterleave column-major: cw[w][pos]=bits[pos*72+w]
    nibbles=[]; ncorr=0
    for w in range(72):
        cw=[bits[pos*72+w] for pos in range(7)]
        nib,corr,syn=ham_decode(cw)
        ncorr+=1 if corr else 0
        nibbles.append(nib)
    data=bytes((nibbles[2*i]<<4)|nibbles[2*i+1] for i in range(36))
    return data, ncorr
for (s0,ci,pol) in [(171,7,-1),(322,2,1)]:
    for p in (pol,-pol):
        data,ncorr=decode_frame(s0,ci,p)
        msg=data[:32]; crc=data[32:36]
        calc=zlib.crc32(msg)&0xffffffff
        stored=struct.unpack('>I',crc)[0]
        printable=all(32<=x<127 for x in msg)
        print(f"s0={s0} code={ci} pol={p}: ncorr={ncorr}/72 printable={printable} stored={stored:#010x} calc={calc:#010x} match={calc==stored}")
        print("   msg:",msg)
