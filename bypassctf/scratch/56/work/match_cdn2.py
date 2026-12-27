import numpy as np, sys, glob, os, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import uniform_filter
from multiprocessing import Pool
import fontmatch3 as F3

CHARS=F3.CHARS
def do_font(ttf):
    try: f=ImageFont.truetype(ttf, 240)
    except Exception: return None
    g={}
    for ch in CHARS:
        im=Image.new('L',(600,600),0); d=ImageDraw.Draw(im)
        try: d.text((60,60), ch, font=f, fill=255)
        except Exception: continue
        a=np.asarray(im,dtype=np.float64)/255.0
        m=F3.norm_mask(a,0.5)
        if m is not None: g[ch]=m
    return (ttf,g)
def init_worker(o):
    global OBS; OBS=o
def main():
    obs=F3.load_obs()
    ttfs=sorted(glob.glob('/home/thinh/ctf/bypassctf/scratch/56/work/cdnfonts/ttf2/*.ttf'))
    print('fonts',len(ttfs)); sys.stdout.flush()
    out={}
    with Pool(14, initializer=init_worker, initargs=(obs,)) as p:
        for i,r in enumerate(p.imap_unordered(do_font, ttfs, chunksize=4)):
            if r is None: continue
            ttf,g=r
            rows={}
            for lab,m in obs.items():
                best=sorted(((F3.corr(m,tm),ch) for ch,tm in g.items()), reverse=True)[:3]
                rows[lab]=[(round(s,3),ch) for s,ch in best]
            out[ttf]=rows
    json.dump(out,open('/home/thinh/ctf/bypassctf/scratch/56/work/match_cdn2_results.json','w'))
    scored=[]
    for ttf,rows in out.items():
        vals=[rows[l][0][0] for l in rows if rows[l]]
        if vals: scored.append((sum(vals)/len(vals), ttf))
    scored.sort(reverse=True)
    print('TOP:')
    for s,t in scored[:20]: print(round(s,3), os.path.basename(t))
    for s,t in scored[:3]:
        print('==',os.path.basename(t), round(s,3))
        rows=out[t]
        for lab in sorted(rows): print('  ',lab, rows[lab])
if __name__=='__main__': main()
