import numpy as np, glob, os, sys, json
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

obs=np.load('/home/thinh/ctf/bypassctf/scratch/56/work2/obs_masks.npz')
obs={k:obs[k] for k in obs.files}
GH,GW=obs['T1'].shape
print('masks', GH,GW, list(obs.keys()))
SHEARS=[-0.35,-0.25,-0.15,-0.05,0.0,0.05,0.15,0.25,0.35]
def shear_img(mask, k):
    im=Image.fromarray((np.clip(mask,0,1)*255).astype(np.uint8))
    cy=GH/2.0
    data=(1, -k, k*cy, 0, 1, 0)
    out=im.transform((GW,GH), Image.AFFINE, data, resample=Image.BILINEAR)
    return np.asarray(out,dtype=np.float32)/255.0
# precompute sheared observed
targets=['T1','T2','T3','T4','T5','T6']
want=['B','Y','P','A','S','S']
OBS={lab:[shear_img(obs[lab],k) for k in SHEARS] for lab in targets}
def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))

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

def do_font(ttf):
    try: f=ImageFont.truetype(ttf, 180)
    except Exception: return None
    m={}
    for ch in set(want):
        r=render_char(f,ch)
        if r is not None: m[ch]=r
    if any(ch not in m for ch in set(want)): return None
    per=[]; sc=0.0
    for lab,ch in zip(targets,want):
        best=max(corr(o, m[ch]) for o in OBS[lab])
        per.append(round(best,3)); sc+=best
    return (ttf, round(sc/len(targets),4), per)

if __name__=='__main__':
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
        for i,r in enumerate(p.imap_unordered(do_font, ttfs, chunksize=8)):
            if r: res.append(r)
            if i%500==0: print(i,len(res),flush=True)
    res.sort(key=lambda x:-x[1])
    json.dump(res, open('/home/thinh/ctf/bypassctf/scratch/56/work2/fontmatch5_results.json','w'))
    for ttf,sc,per in res[:40]:
        print(round(sc,3), per, ttf)
