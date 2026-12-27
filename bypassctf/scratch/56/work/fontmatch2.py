import numpy as np, sys, glob, os
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load, band
from PIL import Image, ImageDraw, ImageFont

GW,GH=112,48
def logrender(A,f0,f1,H=160):
    T,F=A.shape
    lf=np.geomspace(f0,f1,H)
    idx=np.clip(((lf-f0)/(f1-f0)*(F-1)).astype(int),0,F-1)
    return A[:,idx]

def norm_mask(arr, thr=0.35):
    img=(np.clip(arr,0,1).T[::-1]*255).astype(np.uint8)
    im=Image.fromarray(img)
    a=np.asarray(im,dtype=float)/255.0
    b=a>thr
    ys,xs=np.nonzero(b)
    if len(xs)<20: return None
    sub=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    im2=sub.resize((GW,GH),Image.BILINEAR)
    return (np.asarray(im2,dtype=float)/255.0)

def font_glyphs(ttf, chars):
    try: f=ImageFont.truetype(ttf, 240)
    except Exception: return {}
    out={}
    for ch in chars:
        im=Image.new('L',(600,600),0); d=ImageDraw.Draw(im)
        try: d.text((60,60), ch, font=f, fill=255)
        except Exception: continue
        a=np.asarray(im,dtype=float)/255.0
        ys,xs=np.nonzero(a>0.5)
        if len(xs)<20: continue
        sub=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)).resize((GW,GH),Image.BILINEAR)
        out[ch]=np.asarray(sub,dtype=float)/255.0
    return out

def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))

def main():
    x=np.concatenate([load(i) for i in (1,2,3)])
    top=band(x,nfft=1024,hop=64,f0=5200,f1=8500,topdb=12)
    bot=band(x,nfft=1024,hop=64,f0=2200,f1=5100,topdb=12)
    Lt=logrender(top,5200,8500,160); Lb=logrender(bot,2200,5100,150)
    tb=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
    bb=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]
    obs={}
    for lab,a,b in tb: obs[lab]=norm_mask(Lt[a:b])
    for lab,a,b in bb: obs[lab]=norm_mask(Lb[a:b])
    chars="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    ttfs=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/fonts/*/*.ttf'))
    print('fonts',len(ttfs))
    import json
    res={}
    for ttf in ttfs:
        g=font_glyphs(ttf,chars)
        if not g: continue
        fam=ttf.split('/')[-2]
        rows={}
        for lab,m in obs.items():
            if m is None: continue
            best=sorted(((corr(m,tm),ch) for ch,tm in g.items()), reverse=True)[:4]
            rows[lab]=[(round(s,3),ch) for s,ch in best]
        res[fam]=rows
    json.dump(res,open('/home/thinh/ctf/bypassctf/scratch/56/work/fontmatch2_results.json','w'))
    scored=[]
    for fam,rows in res.items():
        bests=[rows[l][0][0] for l in rows if l in rows]
        scored.append((float(np.mean(bests)),fam))
    scored.sort(reverse=True)
    print('TOP fonts:')
    for sc,fam in scored[:25]: print(f'  {sc:.3f} {fam}')

if __name__=='__main__': main()
