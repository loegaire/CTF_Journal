import numpy as np, glob, os
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

def check(path):
    try: f=ImageFont.truetype(path, 200)
    except Exception: return None
    im=Image.new('L',(600,600),0); d=ImageDraw.Draw(im)
    try: d.text((100,100),'A',font=f,fill=255)
    except Exception: return None
    a=np.asarray(im)>128
    ys,xs=np.nonzero(a)
    if len(xs)<50: return None
    sub=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    rows=sub.sum(axis=1)
    H=sub.shape[0]
    # find an empty row band in lower half (60%-95%) separating bottom bar
    lo=int(H*0.55); hi=int(H*0.97)
    empty=rows==0
    # bottom bar: last ink row
    last=np.nonzero(rows>0)[0][-1]
    # find gap: scan upward from last row while ink>0 to find contiguous bottom component
    r=last
    while r>0 and rows[r]>0: r-=1
    gap_start=r
    while r>0 and rows[r]==0: r-=1
    gap_len=gap_start-r
    bar_h=last-gap_start
    if gap_len>=max(2,int(H*0.03)) and bar_h>=max(2,int(H*0.03)) and gap_start>H*0.5:
        return (path, round(bar_h/H,2), round(gap_len/H,2))
    return None

if __name__=='__main__':
    files=[]
    for pat in ['work/fonts/**/*.ttf','work/cdnfonts/**/*.ttf','work/cdnfonts/**/*.otf','work/dafont/**/*.ttf','work/propfonts/*.ttf','/usr/share/fonts/**/*.ttf','/usr/share/fonts/**/*.otf']:
        files+=glob.glob(pat, recursive=True)
    files=[f for f in files if f.lower().endswith(('.ttf','.otf'))]
    out=[]
    with Pool(os.cpu_count()) as p:
        for r in p.imap_unordered(check, files, chunksize=16):
            if r: out.append(r)
    print('candidates',len(out))
    for r in out[:80]: print(r)
