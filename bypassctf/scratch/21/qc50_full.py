import sys, json, zlib, numpy as np
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq49_delta_answer.txt').read().strip()+"\n"+open('seq49_mosaic_answer.txt').read().strip()
blocks=chain.get_seq(50,prev)
fd={n:d for n,d in blocks[0][1]}
recv=json.loads(fd['receiver.json'])
sync=recv['sync']; codes=np.array(recv['chip_candidates'],dtype=np.float64)  # (10,31)
cap=np.frombuffer(fd['capture.i16'],dtype='<i2').astype(np.float64)
L=len(cap); ps=np.concatenate([[0.0],np.cumsum(cap)])
NCH=16*31 + 504*31  # 16120
c=np.arange(NCH); cstart=3*c + c//19; clen=3 + (c%19==18)
def ham_decode(bits):
    # bits: (504,) -> (7,72) pos-major
    b=bits.reshape(7,72).copy()
    s0=b[0]^b[2]^b[4]^b[6]
    s1=b[1]^b[2]^b[5]^b[6]
    s2=b[3]^b[4]^b[5]^b[6]
    idx=s0+2*s1+4*s2
    for w in np.nonzero(idx)[0]:
        b[idx[w]-1,w]^=1
    nib=(b[2]<<3)|(b[4]<<2)|(b[5]<<1)|b[6]
    data=bytes(((int(nib[2*i])<<4)|int(nib[2*i+1])) for i in range(36))
    return data, int((idx>0).sum())
hits=[]
for s in range(0,513):
    starts=s+cstart; ends=starts+clen
    means=(ps[ends]-ps[starts])/clen
    M=means[496:].reshape(504,31)
    D=M@codes.T  # (504,10)
    for ci in range(10):
        for pol in (1,-1):
            bits=(D[:,ci]*pol>0).astype(np.int64)
            data,ncorr=ham_decode(bits)
            msg=data[:32]
            stored=int.from_bytes(data[32:36],'big')
            calc=zlib.crc32(msg)&0xffffffff
            if calc==stored:
                print("CRC HIT s=%d ci=%d pol=%d ncorr=%d msg=%r"%(s,ci,pol,ncorr,msg), flush=True)
                hits.append((s,ci,pol,ncorr,msg))
print("done, hits",len(hits))
