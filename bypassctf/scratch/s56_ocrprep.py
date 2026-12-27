import wave, numpy as np
from PIL import Image, ImageFilter

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

def band_gray(d, sr, f0, f1, ncols=600, nrows=90):
    nfft=1024; hop=(len(d)-nfft)//ncols
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=f0)&(bins<=f1)
    M=np.empty((ncols, sel.sum()))
    for c in range(ncols):
        seg=d[c*hop:c*hop+nfft]*np.hanning(nfft)
        M[c]=np.abs(np.fft.rfft(seg))[sel]**2
    L=10*np.log10(M+1e-9)
    R=np.empty((ncols,nrows))
    for r in range(nrows):
        a=r*L.shape[1]//nrows; b=(r+1)*L.shape[1]//nrows
        R[:,r]=L[:,a:b].mean(axis=1)
    return R.T[::-1]

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    for nm,(f0,f1) in (("top",(5450,8150)),("bot",(2300,5050))):
        R=band_gray(d,sr,f0,f1)
        lo,hi=np.percentile(R,40),np.percentile(R,75)
        G=((R-lo)/(hi-lo)).clip(0,1)
        img=Image.fromarray((G*255).astype(np.uint8)).resize((1800,270), Image.LANCZOS)
        img=img.filter(ImageFilter.GaussianBlur(2))
        # threshold to binary, then blur slightly for OCR friendliness
        arr=np.array(img)
        b=(arr>110).astype(np.uint8)*255
        out=Image.fromarray(255-b).filter(ImageFilter.GaussianBlur(1))
        out.save(f"/home/thinh/ctf/bypassctf/scratch/56_ocr_{i}_{nm}.png")
print("saved")
