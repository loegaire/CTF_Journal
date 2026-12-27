import wave, numpy as np, struct

files=[f"Transmission_0{i}.wav" for i in (1,2,3)]
# 1) RIFF structure
for fn in files:
    raw=open(fn,'rb').read()
    print(fn, "size", len(raw), "header riff", raw[:4], raw[8:12])
    pos=12
    while pos+8<=len(raw):
        cid=raw[pos:pos+4]; sz=struct.unpack('<I', raw[pos+4:pos+8])[0]
        print("  chunk", cid, "size", sz, "at", pos)
        pos+=8+sz+(sz&1)
    print("  end at", pos, "leftover", len(raw)-pos)

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.int64)
    return d, sr

D={}
for i,fn in enumerate(files,1):
    d,sr=load(fn); D[i]=d
    # LSB checks
    lsb=(d & 1).astype(np.uint8)
    bits="".join(map(str,lsb[:64])); print(i,"first lsb bits:", bits[:64])
    # pack LSBs into bytes and look for ascii or zlib
    b=np.packbits(lsb[:len(lsb)//8*8]).tobytes()
    printable=sum(32<=c<127 for c in b[:2000])
    print(i,"LSB bytes printable frac", round(printable/2000,2), "head", b[:32])
    # bit 1 and bit 2 also
    for bit in (1,2,3):
        bb=np.packbits(((d>>bit)&1).astype(np.uint8)[:len(lsb)//8*8]).tobytes()
        print(f"  bit{bit} printable", round(sum(32<=c<127 for c in bb[:2000])/2000,2), "head", bb[:24])
    # check headers: sample stats
    print(f"  first samples {d[:12].tolist()}")

# 3) cross-correlation between files' HF noise and LF signals
def hf(d, sr):
    F=np.fft.rfft(d.astype(float)); fr=np.fft.rfftfreq(len(d),1/sr)
    F=np.where(fr>2000, F, 0)
    return np.fft.irfft(F, len(d))
H={i:hf(D[i], 24000) for i in D}
for a,b in ((1,2),(1,3),(2,3)):
    x=H[a]; y=H[b]
    # normalized cross-correlation via FFT
    n=len(x)
    c=np.fft.irfft(np.fft.rfft(x)*np.conj(np.fft.rfft(y)), n)
    c/= (np.linalg.norm(x)*np.linalg.norm(y))
    k=np.argmax(np.abs(c))
    print(f"HF xcorr files {a},{b}: peak {c[k]:.3f} at lag {k if k<n//2 else k-n} ({k} mod n)")
