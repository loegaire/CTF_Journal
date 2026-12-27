import numpy as np, sys, glob, os, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import uniform_filter
from multiprocessing import Pool

GW,GH=96,32
def band(x,nfft,hop,f0,f1,topdb=12,bgq=50):
    w=np.hanning(nfft)
    fr=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(fr*w,axis=1))
    f=np.fft.rfftfreq(nfft,1/24000)
    m=(f>=f0)&(f<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    A=np.clip(D-bg,0,topdb)/topdb
    return uniform_filter(A,(3,3),mode='nearest')

def norm_mask(arr, thr=0.30):
    b=(arr>thr)
    ys,xs=np.nonzero(b)
    if len(xs)<20: return None
    sub=b[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((sub*255).astype(np.uint8)).resize((GW,GH), Image.BILINEAR)
    return (np.asarray(im)>100).astype(np.float64)

TOP=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
 ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
 ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BOT=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
 ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]

def load_obs():
    x=np.concatenate([load(i) for i in '123'])
    top=band(x,2048,32,5480,8100)
    bot=band(x,2048,32,2330,4950)
    obs={}
    for lab,a,b in TOP:
        obs[lab]=norm_mask(top[2*a:2*b].T[::-1])
    for lab,a,b in BOT:
        obs[lab]=norm_mask(bot[2*a:2*b].T[::-1])
    return {k:v for k,v in obs.items() if v is not None}

def corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-9))

CHARS="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
def do_font(ttf):
    try: f=ImageFont.truetype(ttf, 240)
    except Exception: return None
    g={}
    for ch in CHARS:
        im=Image.new('L',(600,600),0); d=ImageDraw.Draw(im)
        try: d.text((60,60), ch, font=f, fill=255)
        except Exception: continue
        a=np.asarray(im,dtype=np.float64)/255.0
        m=norm_mask(a,0.5)
        if m is not None: g[ch]=m
    return (ttf,g)

def init_worker(o):
    global OBS; OBS=o

def main():
    obs=load_obs()
    print('observed:',{k:v.shape for k,v in list(obs.items())[:2]}, len(obs)); sys.stdout.flush()
    ttfs=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/fonts/*/*.ttf'))+sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/propfonts/*.ttf'))
    print('fonts',len(ttfs)); sys.stdout.flush()
    with Pool(14, initializer=init_worker, initargs=(obs,)) as p:
        out={}
        for i,r in enumerate(p.imap_unordered(do_font, ttfs, chunksize=4)):
            if r is None: continue
            ttf,g=r
            rows={}
            for lab,m in obs.items():
                best=sorted(((corr(m,tm),ch) for ch,tm in g.items()), reverse=True)[:3]
                rows[lab]=[(round(s,3),ch) for s,ch in best]
            out[ttf]=rows
            if i%100==0: print(i, flush=True)
    json.dump(out,open('/home/thinh/ctf/bypassctf/scratch/56/work/fontmatch3_results.json','w'))
    scored=sorted(((sum(rows[l][0][0] for l in rows)/len(rows), ttf) for ttf,rows in out.items()),reverse=True)
    print('TOP:')
    for sc,ttf in scored[:25]: print(f'{sc:.3f} {ttf.split("/")[-2]}')
    print('\nDetails for top 5:')
    for sc,ttf in scored[:5]:
        print('==',ttf.split('/')[-2],round(sc,3))
        rows=out[ttf]
        for lab in obs: print('  ',lab,rows[lab])

if __name__=='__main__':
    main()
