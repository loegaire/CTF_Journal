import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

def blobs(binm):
    H,W=binm.shape
    seen=np.zeros_like(binm)
    out=[]
    for y in range(H):
        for x in range(W):
            if binm[y,x] and not seen[y,x]:
                st=[(y,x)]; seen[y,x]=1; pts=[]
                while st:
                    cy,cx=st.pop(); pts.append((cy,cx))
                    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        ny,nx=cy+dy,cx+dx
                        if 0<=ny<H and 0<=nx<W and binm[ny,nx] and not seen[ny,nx]:
                            seen[ny,nx]=1; st.append((ny,nx))
                if len(pts)>=25:
                    ys=[p[0] for p in pts]; xs=[p[1] for p in pts]
                    out.append((max(xs)-min(xs)+1, max(ys)-min(ys)+1, len(pts), min(xs),min(ys),max(xs),max(ys)))
    return out

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=1024; ncols=120; hop=(len(d)-nfft)//ncols
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=2200)&(bins<=8200)
    M=np.empty((ncols, sel.sum()))
    for c in range(ncols):
        seg=d[c*hop:c*hop+nfft]*np.hanning(nfft)
        M[c]=np.abs(np.fft.rfft(seg))[sel]**2
    L=10*np.log10(M+1e-9)
    # top rows: collapse to 48 freq rows
    R=np.empty((ncols,48))
    for r in range(48):
        a=r*L.shape[1]//48; b=(r+1)*L.shape[1]//48
        R[:,r]=L[:,a:b].mean(axis=1)
    R=R.T[::-1]  # freq up
    th=np.percentile(R,60)
    binm=R>th
    bl=blobs(binm)
    print(f"=== file {i}: {len(bl)} blobs (>=25 cells) at {ncols}x48 grid, threshold p60")
    # print blob ASCII for the 12 largest
    bl.sort(key=lambda t:-t[2])
    for (w,h,n,x0,ys0,x1,ys1) in bl[:12]:
        print(f"  blob w={w} h={h} n={n} x={x0}-{x1} y={ys0}-{ys1}")
        sub=binm[ys0:ys1+1, x0:x1+1]
        for row in sub:
            print("   "+"".join("#" if v else "." for v in row))
