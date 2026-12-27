import numpy as np, wave, glob, os, sys, json
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

DIR='/home/thinh/ctf/bypassctf/artifacts/56'
def load(i):
    w=wave.open(f'{DIR}/Transmission_0{i}.wav','rb')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)

def band(x,nfft,hop,f0,f1,topdb=12,bgq=50):
    w=np.hanning(nfft)
    fr=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(fr*w,axis=1))
    f=np.fft.rfftfreq(nfft,1/24000)
    m=(f>=f0)&(f<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    return np.clip(D-bg,0,topdb)/topdb

TOPB=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
 ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
 ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BOTB=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
 ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]

GW,GH=48,72

def norm_mask(arr, thr=0.35):
    b=(arr>thr)
    ys,xs=np.nonzero(b)
    if len(xs)<30: return None
    sub=arr[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((np.clip(sub,0,1)*255).astype(np.uint8)).resize((GW,GH), Image.BILINEAR)
    return np.asarray(im,dtype=np.float32)/255.0

def load_obs():
    x=np.concatenate([load(i) for i in (1,2,3)])
    top=band(x,512,32,5480,8100); bot=band(x,512,32,2330,4950)
    obs={}
    for lab,a,b in TOPB:
        obs[lab]=norm_mask(top[2*a:2*b].T[::-1])
    for lab,a,b in BOTB:
        obs[lab]=norm_mask(bot[2*a:2*b].T[::-1])
    return {k:v for k,v in obs.items() if v is not None}

def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))

def shear_img(mask, k):
    # mask (GH,GW) float; shift x by k*(y - GH/2)
    im=Image.fromarray((mask*255).astype(np.uint8))
    # affine: x' = x + k*(y-cy) => inverse map x = x' - k*(y-cy)
    cy=GH/2.0
    data=(1, -k, k*cy, 0, 1, 0)  # a,b,c,d,e,f: x_in = a*x_out + b*y_out + c
    out=im.transform((GW,GH), Image.AFFINE, data, resample=Image.BILINEAR)
    return np.asarray(out,dtype=np.float32)/255.0

CHARS="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789{}_"
SHEARS=[-0.3,-0.2,-0.1,0.0,0.1,0.2,0.3]

def render_char(f, ch, size=180):
    im=Image.new('L',(600,600),0); d=ImageDraw.Draw(im)
    try: d.text((80,80), ch, font=f, fill=255)
    except Exception: return None
    a=np.asarray(im,dtype=np.float32)/255.0
    b=a>0.5
    ys,xs=np.nonzero(b)
    if len(xs)<30: return None
    sub=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im2=Image.fromarray((sub*255).astype(np.uint8)).resize((GW,GH), Image.BILINEAR)
    return np.asarray(im2,dtype=np.float32)/255.0

def do_font(args):
    ttf, T1 = args
    try:
        f=ImageFont.truetype(ttf, 180)
    except Exception:
        return None
    scores={}
    for ch in 'BYPA':
        m=render_char(f,ch)
        if m is None: continue
        best=max(corr(T1, shear_img(m,k)) for k in SHEARS)
        scores[ch]=round(best,4)
    # stage1: B score
    if 'B' not in scores: return None
    return (ttf, scores)

def main():
    obs=load_obs()
    np.savez('/home/thinh/ctf/bypassctf/scratch/56/work2/obs_masks.npz', **obs)
    T1=obs.get('T1')
    print('obs', list(obs.keys()), T1.shape)
    ttfs=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/fonts/*/*.ttf'))
    ttfs+=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/cdnfonts/*/*.ttf'))
    ttfs+=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/dafont/*/*.ttf'))
    ttfs+=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/propfonts/*.ttf'))
    ttfs+=sorted(glob.glob('/usr/share/fonts/**/*.ttf', recursive=True))
    ttfs+=sorted(glob.glob('/usr/share/fonts/**/*.otf', recursive=True))
    ttfs=sorted(set(ttfs))
    print('fonts', len(ttfs)); sys.stdout.flush()
    res=[]
    with Pool(14) as p:
        for i,r in enumerate(p.imap_unordered(do_font, [(t,T1) for t in ttfs], chunksize=8)):
            if r is not None: res.append(r)
            if i%500==0: print(i, len(res), flush=True)
    res.sort(key=lambda x: -x[1].get('B',0))
    json.dump(res, open('/home/thinh/ctf/bypassctf/scratch/56/work2/fontmatch4_stage1.json','w'))
    for ttf,s in res[:40]:
        print(round(s.get('B',0),3), s, ttf)

if __name__=='__main__':
    main()
