import numpy as np, glob, sys, os, json
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

obs=np.load('work2/masks3.npz')
OBS={'B':'T1B','P':'T3P','A':'T4A','S':'T5S','E':'T9E','U':'T12U'}
W,H=72,48
def norm(b):
    im=Image.fromarray((b*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    return np.asarray(im)>110
O={k:norm(obs[v][::-1]) for k,v in OBS.items()}

def iou(a,b): return (a&b).sum()/max(1,(a|b).sum())

def render_glyph(f,ch):
    im=Image.new('L',(1000,1000),0); d=ImageDraw.Draw(im)
    try: d.text((150,150), ch, font=f, fill=255)
    except Exception: return None
    a=np.asarray(im)>110
    ys,xs=np.nonzero(a)
    if len(xs)<20: return None
    return norm(a[ys.min():ys.max()+1, xs.min():xs.max()+1])

def do_font(path):
    try: f=ImageFont.truetype(path, 400)
    except Exception: return None
    sc={}
    for ch in OBS:
        g=render_glyph(f,ch)
        if g is None: return None
        sc[ch]=float(iou(g,O[ch]))
    return (sum(sc.values())/len(sc), path, sc)

if __name__=='__main__':
    files=[]
    for pat in sys.argv[2:]:
        files+=glob.glob(pat, recursive=True)
    files=[f for f in files if f.lower().endswith(('.ttf','.otf'))]
    res=[]
    with Pool(os.cpu_count()) as p:
        for r in p.imap_unordered(do_font, files, chunksize=8):
            if r: res.append(r)
    res.sort(key=lambda t:-t[0])
    out=open(sys.argv[1],'w')
    for avg,path,sc in res[:30]:
        out.write(f'{avg:.3f} {path} '+' '.join(f'{k}={v:.2f}' for k,v in sc.items())+'\n')
    out.close()
    print('done',len(res))
