import numpy as np, wave, glob, sys, json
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
GW,GH=56,84
SHEARS=[-0.4,-0.3,-0.2,-0.1,0.0,0.1,0.2,0.3,0.4]
def norm_mask(arr, thr=0.35):
    b=(arr>thr); ys,xs=np.nonzero(b)
    if len(xs)<30: return None
    sub=arr[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((np.clip(sub,0,1)*255).astype(np.uint8)).resize((GW,GH), Image.BILINEAR)
    return np.asarray(im,dtype=np.float32)/255.0
def shear_img(mask,k):
    im=Image.fromarray((np.clip(mask,0,1)*255).astype(np.uint8))
    cy=GH/2.0; data=(1,-k,k*cy,0,1,0)
    return np.asarray(im.transform((GW,GH),Image.AFFINE,data,resample=Image.BILINEAR),dtype=np.float32)/255.0
def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))
# observed
x=np.concatenate([load(i) for i in (1,2,3)])
top=band(x,512,32,5480,8100); bot=band(x,512,32,2330,4950)
def cell_time(i):
    a=0.47+1.77*(i-1); return a, a+1.77
def obs_cell(A,i):
    a,b=cell_time(i)
    return norm_mask(A[int(a*750):int(b*750)].T[::-1])  # hop32: frame = t*750
OBS={}
for i in range(1,17): OBS[f'T{i}']=obs_cell(top,i)
for i in range(1,12): OBS[f'B{i}']=obs_cell(bot,i)
np.savez('/home/thinh/ctf/bypassctf/scratch/56/work2/obs_grid.npz', **{k:v for k,v in OBS.items() if v is not None})
targets=['T1','T2','T3','T4','T5','T6']; want=['B','Y','P','A','S','S']
OBSH={lab:[shear_img(OBS[lab],k) for k in SHEARS] for lab in targets if OBS.get(lab) is not None}
CHARS="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
def render_char(f,ch,size=180):
    im=Image.new('L',(600,600),0); d=ImageDraw.Draw(im)
    try: d.text((80,80),ch,font=f,fill=255)
    except Exception: return None
    a=np.asarray(im,dtype=np.float32)/255.0
    b=a>0.5; ys,xs=np.nonzero(b)
    if len(xs)<30: return None
    sub=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im2=Image.fromarray((sub*255).astype(np.uint8)).resize((GW,GH),Image.BILINEAR)
    return np.asarray(im2,dtype=np.float32)/255.0
def do_font(ttf):
    try: f=ImageFont.truetype(ttf,180)
    except Exception: return None
    m={}
    for ch in set(want):
        r=render_char(f,ch)
        if r is not None: m[ch]=r
    if any(c not in m for c in set(want)): return None
    per=[]; sc=0
    for lab,ch in zip(targets,want):
        if OBSH.get(lab) is None: per.append(0); continue
        b=max(corr(o,m[ch]) for o in OBSH[lab]); per.append(round(b,3)); sc+=b
    return (ttf, round(sc/6,4), per)
if __name__=='__main__':
    ttfs=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/fonts/*/*.ttf'))+sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/cdnfonts/*/*.ttf'))+sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/dafont/*/*.ttf'))+sorted(glob.glob('/usr/share/fonts/**/*.ttf',recursive=True))+sorted(glob.glob('/usr/share/fonts/**/*.otf',recursive=True))
    ttfs=sorted(set(ttfs)); print('fonts',len(ttfs)); sys.stdout.flush()
    res=[]
    with Pool(14) as p:
        for i,r in enumerate(p.imap_unordered(do_font,ttfs,chunksize=8)):
            if r: res.append(r)
            if i%500==0: print(i,len(res),flush=True)
    res.sort(key=lambda x:-x[1])
    json.dump(res,open('/home/thinh/ctf/bypassctf/scratch/56/work2/fontmatch6_results.json','w'))
    for r in res[:30]: print(round(r[1],3), r[2], r[0].split('/')[-1])
