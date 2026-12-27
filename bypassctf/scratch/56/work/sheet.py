import numpy as np, sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load
from PIL import Image, ImageDraw
from scipy.ndimage import uniform_filter

def band(x,nfft,hop,f0,f1,topdb=12,bgq=50):
    w=np.hanning(nfft)
    fr=np.lib.stride_tricks.sliding_window_view(x,nfft)[::hop]
    S=np.abs(np.fft.rfft(fr*w,axis=1))
    f=np.fft.rfftfreq(nfft,1/24000)
    m=(f>=f0)&(f<=f1)
    D=20*np.log10(S[:,m]+1e-6)
    bg=np.percentile(D,bgq,axis=0)
    A=np.clip(D-bg,0,topdb)/topdb
    A=uniform_filter(A,(3,3),mode='nearest')
    return A

x=np.concatenate([load(i) for i in '123'])
TOPB=[('T1',176,872),('T2',872,1217),('T3',1217,2154),('T4',2154,2835),('T5',2835,3516),('T6',3516,4191),
 ('T7',4191,4833),('T8',4833,5543),('T9',5543,6173),('T10',6173,6831),('T11',6831,7468),('T12',7468,8129),
 ('T13',8129,8816),('T14',8796,9477),('T15',9477,10130),('T16',10130,10866)]
BOTB=[('B1',180,860),('B2',790,1490),('B3',1480,2190),('B4',2150,2890),('B5',2800,3520),('B6',3500,4200),
 ('B7',4200,4855),('B8',4855,5497),('B9',5498,6208),('B10',6207,6837),('B11',6837,7489)]
# nfft=2048 hop=32 -> frame f in hop64 coords maps to 2*f in hop32 coords; band f0/f1 same
top=band(x,2048,32,5480,8100)
bot=band(x,2048,32,2330,4950)
def crop(A,a,b,ymin=0.35):
    c=A[2*a:2*b].T[::-1]   # (F,W) with high freq first
    m=c>ymin
    ys,xs=np.nonzero(m)
    if len(xs)<10: return None
    return c[ys.min():ys.max()+1, xs.min():xs.max()+1]

def mk(letters):
    rows=[]
    for lab,a,b in letters:
        c=crop(top if lab.startswith('T') else bot,a,b)
        rows.append((lab,c))
    return rows

def sheet(rows, path, H=140):
    ims=[]
    for lab,c in rows:
        if c is None: continue
        h,w=c.shape
        sc=H/h
        im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((max(1,int(w*sc)),H), Image.LANCZOS)
        ims.append((lab,im))
    W=sum(im.width+8 for _,im in ims)+10
    out=Image.new('L',(W,H+26),30)
    d=ImageDraw.Draw(out)
    x0=4
    for lab,im in ims:
        out.paste(im,(x0,22))
        d.text((x0+2,4),lab,fill=255)
        x0+=im.width+8
    out.save(path)
    print(path,out.size,[lab for lab,_ in ims])

sheet(mk(TOPB),'sheet_top.png')
sheet(mk(BOTB),'sheet_bot.png')

def sheet_chunks(rows, pref, per=4, H=150):
    ims=[]
    for lab,c in rows:
        if c is None: continue
        h,w=c.shape
        sc=H/h
        im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((max(1,int(w*sc)),H), Image.LANCZOS)
        ims.append((lab,im))
    for i in range(0,len(ims),per):
        sub=ims[i:i+per]
        W=sum(im.width+10 for _,im in sub)+10
        out=Image.new('L',(W,H+26),30); d=ImageDraw.Draw(out)
        x0=4
        for lab,im in sub:
            out.paste(im,(x0,22)); d.text((x0+2,4),lab,fill=255); x0+=im.width+10
        out.save(f'{pref}_{i//per}.png'); print(f'{pref}_{i//per}.png',out.size,[l for l,_ in sub])
sheet_chunks(mk(TOPB),'st')
sheet_chunks(mk(BOTB),'sb')
sheet_chunks(mk(TOPB),'st2',per=2,H=220)
sheet_chunks(mk(BOTB),'sb2',per=2,H=220)
