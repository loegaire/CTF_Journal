import numpy as np, sys, os, glob
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load, band
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import median_filter

GW=96; GH=32
def norm_mask(arr, thr=0.35):
    b=(arr>thr)
    ys,xs=np.nonzero(b)
    if len(xs)<20: return None
    sub=b[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((sub*255).astype(np.uint8)).resize((GW,GH), Image.BILINEAR)
    return (np.asarray(im)>100).astype(np.float64)

def font_glyphs(ttf, chars):
    try:
        f=ImageFont.truetype(ttf, 220)
    except Exception:
        return {}
    out={}
    for ch in chars:
        im=Image.new('L',(500,500),0); d=ImageDraw.Draw(im)
        try: d.text((40,40), ch, font=f, fill=255)
        except Exception: continue
        a=np.asarray(im,dtype=np.float64)/255.0
        m=norm_mask(a,0.5)
        if m is not None: out[ch]=m
    return out

def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))

def load_observed():
    top=band(np.concatenate([load(i) for i in '123']),nfft=1024,hop=64,f0=5480,f1=8100,topdb=12)
    bot=band(np.concatenate([load(i) for i in '12']),nfft=1024,hop=64,f0=2330,f1=4950,topdb=12)
    top_boxes=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
     ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
     ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
    bot_boxes=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
     ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7282)]
    obs={}
    for lab,a,b in top_boxes:
        obs[lab]=norm_mask(top[a:b].T[::-1],0.35)
    for lab,a,b in bot_boxes:
        obs[lab]=norm_mask(bot[a:b].T[::-1],0.35)
    return {k:v for k,v in obs.items() if v is not None}

def main():
    chars="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    obs=load_observed()
    print('observed glyphs:', list(obs))
    ttfs=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/fonts/*/*.ttf'))
    print('fonts:',len(ttfs))
    import json
    results={}
    for ttf in ttfs:
        g=font_glyphs(ttf,chars)
        if not g: continue
        fam=ttf.split('/')[-2]
        rows={}
        for lab,m in obs.items():
            best=sorted(((corr(m,tm),ch) for ch,tm in g.items()), reverse=True)[:3]
            rows[lab]=[(round(s,3),ch) for s,ch in best]
        results[fam]=rows
    json.dump(results, open('/home/thinh/ctf/bypassctf/scratch/56/work/fontmatch_results.json','w'))
    # rank fonts by mean best score
    scored=[]
    for fam,rows in results.items():
        bests=[rows[l][0][0] for l in rows]
        scored.append((float(np.mean(bests)), fam))
    scored.sort(reverse=True)
    print('top fonts by mean best corr:')
    for sc,fam in scored[:20]:
        print(f'  {sc:.3f} {fam}')
    print('\nper-observed top matches for top 5 fonts:')
    for sc,fam in scored[:5]:
        print('==',fam, round(sc,3))
        for lab in obs:
            print('  ',lab, results[fam][lab])

if __name__=='__main__': main()
