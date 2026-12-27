import numpy as np, wave, sys
from PIL import Image

DIR='/home/thinh/ctf/bypassctf/scratch/56/wavs'
def load(i):
    w=wave.open(f'{DIR}/Transmission_0{i}.wav','rb')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)

def band_img(x, nfft=1024, hop=128, f0=5500, f1=8500, topdb=12, bgq=50):
    from scipy.ndimage import uniform_filter
    w=np.hanning(nfft)
    frames=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(frames*w,axis=1))
    fr=np.fft.rfftfreq(nfft,1/24000)
    m=(fr>=f0)&(fr<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    A=np.clip(D-bg,0,topdb)/topdb
    A=uniform_filter(A,size=(3,3),mode='nearest')
    return A  # (T, F)

def segments(A, thr=0.35, minlen=15, gapclose=8):
    occ=(A>thr).mean(axis=1)  # fraction of freq rows lit
    # smooth occupancy
    k=np.ones(3)/3; occ=np.convolve(occ,k,'same')
    on = occ>0.12
    # close small gaps
    # find runs
    runs=[]; s=None
    for i,v in enumerate(on):
        if v and s is None: s=i
        if not v and s is not None:
            runs.append([s,i]); s=None
    if s is not None: runs.append([s,len(on)])
    # merge runs with gap <= gapclose
    merged=[]
    for r in runs:
        if merged and r[0]-merged[-1][1] <= gapclose:
            merged[-1][1]=r[1]
        else:
            merged.append(r)
    # filter by minlen
    out=[r for r in merged if r[1]-r[0]>=minlen]
    return out, occ

if __name__=='__main__':
    order=sys.argv[1]; f0=float(sys.argv[2]); f1=float(sys.argv[3]); outprefix=sys.argv[4]
    xs=[load(int(c)) for c in order]
    x=np.concatenate(xs)
    A=band_img(x,f0=f0,f1=f1)
    segs,occ=segments(A)
    print('nseg',len(segs))
    for i,(a,b) in enumerate(segs):
        print(i,a,b,b-a)
    # save contact sheet
    H=A.shape[1]
    tiles=[]
    for i,(a,b) in enumerate(segs):
        g=A[max(0,a-3):b+3]
        img=(np.clip(g,0,1).T[::-1]*255).astype(np.uint8)
        tiles.append((i,a,b,Image.fromarray(img)))
    W=sum(max(t[3].width,60)+20 for t in tiles)
    sheet=Image.new('L',(W*2, H*2+60),30)
    x0=0
    from PIL import ImageDraw
    d=ImageDraw.Draw(sheet)
    for i,a,b,im in tiles:
        im2=im.resize((im.width*2,im.height*2),Image.LANCZOS)
        sheet.paste(im2,(x0,20))
        d.text((x0+5,2),str(i),fill=255)
        x0+=im2.width+20
    sheet.save(outprefix+'_sheet.png')
    print('sheet',outprefix+'_sheet.png',sheet.size)
    # also save full band image
    Image.fromarray((np.clip(A,0,1).T[::-1]*255).astype(np.uint8)).save(outprefix+'_band.png')
