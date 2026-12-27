import struct, sys, numpy as np
from scipy.io import wavfile

path=sys.argv[1]
raw=open(path,'rb').read()
pos=12; chunks={}
while pos+8<=len(raw):
    cid=raw[pos:pos+4].decode('ascii','replace'); csz=struct.unpack('<I',raw[pos+4:pos+8])[0]
    chunks[cid]=raw[pos+8:pos+8+csz]; pos+=8+csz+(csz%2)
pcm=np.frombuffer(chunks['data'],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0]; R=pcm[:,1]
sr=8000
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
freqs=np.fft.rfftfreq(65536,1/sr)

def peaks(sig, c, half=250):
    seg=sig[c-half:c+half]
    sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),65536))
    ml=(freqs>550)&(freqs<1050); mh=(freqs>1050)&(freqs<1800)
    il=np.argmax(sp*ml); ih=np.argmax(sp*mh)
    return freqs[il], freqs[ih], sp[il], sp[ih]

for nm, sig in [('mid',(L+R)/2), ('side',(L-R)/2), ('L',L), ('R',R)]:
    print("===", nm, "std", round(sig.std(),1))
    out=[]
    for k in range(16):
        c=240+k*615+307
        fl,fh,pl,ph = peaks(sig,c)
        li=int(np.argmin(np.abs(FREQS[:4]-fl))); hi=int(np.argmin(np.abs(FREQS[4:]-fh)))
        out.append(f"{li*4+hi:X}")
    print("  pilot classes:", ''.join(out))
    # also print first few exact freqs with powers
    for k in range(3):
        c=240+k*615+307
        fl,fh,pl,ph=peaks(sig,c)
        print(f"   k={k} low={fl:.1f}({pl:.0f}) high={fh:.1f}({ph:.0f})")
