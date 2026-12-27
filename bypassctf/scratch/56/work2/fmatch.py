import numpy as np, glob, sys, os
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

obs=np.load('work2/binary_masks.npz')
OBS={'B':'T1B','P':'T3P','A':'T4A','S':'T5S','E':'T9E','U':'T12U'}
W,H=72,48
def norm(b):
    im=Image.fromarray((b*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)
    return np.asarray(im)>110
O={k:norm(obs[v][::-1]) for k,v in OBS.items()}

def iou(a,b):
    return (a&b).sum()/max(1,(a|b).sum())

def render_glyph(f,ch):
    im=Image.new('L',(800,800),0); d=ImageDraw.Draw(im)
    try: d.text((100,100), ch, font=f, fill=255)
    except Exception: return None
    a=np.asarray(im)>128
    ys,xs=np.nonzero(a)
    if len(xs)<20: return None
    sub=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    return norm(sub)

def do_font(path):
    try:
        f=ImageFont.truetype(path, 300)
    except Exception as e:
        return None
    scores={}
    for ch in OBS:
        g=render_glyph(f,ch)
        if g is None: return None
        scores[ch]=iou(g,O[ch])
    avg=sum(scores.values())/len(scores)
    return (avg, path, scores)

if __name__=='__main__':
    files=[]
    for pat in sys.argv[1:]:
        files+=glob.glob(pat, recursive=True)
    files=[f for f in files if f.lower().endswith(('.ttf','.otf'))]
    print('fonts',len(files))
    res=[]
    with Pool(os.cpu_count()) as p:
        for r in p.imap_unordered(do_font, files, chunksize=8):
            if r: res.append(r)
    res.sort(reverse=True)
    for avg,path,sc in res[:25]:
        print(round(avg,3), os.path.basename(path), {k:round(v,2) for k,v in sc.items()})
    import json
    json.dump([(a,p,{k:float(v) for k,v in s.items()}) for a,p,s in res[:200]], open('work2/fmatch_prop.json','w'))
