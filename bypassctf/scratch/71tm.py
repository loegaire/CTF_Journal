from PIL import Image
import numpy as np
src=np.array(Image.open('scratch/71/y1.jpg').convert('L')).astype(float)
our=np.array(Image.open('artifacts/openfiles/71_wowww.png').convert('L')).astype(float)
H,W=src.shape
oh,ow=our.shape
# take center patch of our
cy,cx=oh//2,ow//2
patch=our[cy-100:cy+100, cx-150:cx+150]
def ncc_map(patch, src):
    # normalized cross correlation via fft
    ph,pw=patch.shape
    p=patch-patch.mean(); pn=np.sqrt((p*p).sum())
    # compute sums over windows using cumsum
    s=src-src.mean()
    # sliding correlation via FFT: correlate s with flipped p -> use fftconvolve
    F=np.fft.rfft2(s, s.shape)
    Pp=np.zeros_like(s); Pp[:ph,:pw]=p
    Fp=np.fft.rfft2(Pp, s.shape)
    corr=np.fft.irfft2(F*Fp.conj(), s.shape)
    # local std via cumsum of s^2
    from numpy.lib.stride_tricks import sliding_window_view
    # too heavy; approximate denominator using global std
    return corr
res=ncc_map(patch, src)
k=np.unravel_index(np.argmax(res), res.shape)
print('best corr value', res[k], 'at', k, ' (patch is center of our at scale 1.0 vs y1)')
# try scales
for scale in (0.5,0.6,0.75,0.9,1.0,1.15,1.3,1.5,1.8,2.0):
    ph,pw=patch.shape
    rp=Image.fromarray(patch.astype(np.uint8)).resize((max(8,int(pw*scale)), max(8,int(ph*scale))))
    p=np.array(rp).astype(float)
    if p.shape[0]>=H or p.shape[1]>=W: continue
    r=ncc_map(p, src)
    k=np.unravel_index(np.argmax(r), r.shape)
    # normalize: correlation / (||p|| * sqrt(sum s^2 in window))
    print(f"scale {scale}: corr raw {r[k]:.0f} at {k} (p shape {p.shape})")
