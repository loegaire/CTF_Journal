import sys, os, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from s56_lines import load, render

FONTS = [
 '/usr/share/fonts/steinberg-petalumascript-fonts/PetalumaScript.otf',
 '/usr/share/fonts/mathjax/MathJax_Script-Regular.otf',
 '/usr/share/fonts/mathjax/STIXMathJax_Script-BoldItalic.otf',
 '/usr/share/fonts/Electroharmonix.otf',
 '/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf',
 '/usr/share/fonts/aajohan-comfortaa-fonts/Comfortaa-Bold.otf',
 '/usr/share/fonts/ARCADECLASSIC.TTF',
]
CHARS = list("abcdefghijklmnopqrstuvwxyz0123456789_")

def norm_img(a, size=48):
    ys,xs=np.nonzero(a)
    if len(xs)==0: return None
    a=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    im=Image.fromarray((a*255).astype(np.uint8)).resize((size,size))
    return (np.array(im)>100).astype(float)

def render_char(font, ch, size=48):
    im=Image.new('L',(260,260),0)
    d=ImageDraw.Draw(im)
    try: d.text((20,20), ch, font=font, fill=255)
    except Exception: return None
    a=(np.array(im)>100).astype(float)
    return norm_img(a, size)

def build_templates():
    tm={}
    for fp in FONTS:
        if not os.path.exists(fp): continue
        try: font=ImageFont.truetype(fp, 170)
        except Exception: continue
        tl={}
        for ch in CHARS:
            t=render_char(font, ch)
            if t is not None: tl[ch]=t
        if tl: tm[os.path.basename(fp)]=tl
    return tm

def comps(binm):
    H,W=binm.shape
    seen=np.zeros_like(binm,dtype=bool)
    out=[]
    for y in range(H):
        for x in range(W):
            if binm[y,x] and not seen[y,x]:
                st=[(y,x)]; seen[y,x]=1; pts=[]
                while st:
                    cy,cx=st.pop(); pts.append((cy,cx))
                    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
                        ny,nx=cy+dy,cx+dx
                        if 0<=ny<H and 0<=nx<W and binm[ny,nx] and not seen[ny,nx]:
                            seen[ny,nx]=1; st.append((ny,nx))
                if len(pts)>60: out.append(pts)
    return out

TM=build_templates()
print("fonts:", list(TM))
for fi in (1,2,3):
    d,sr=load(f"/home/thinh/ctf/bypassctf/artifacts/56/Transmission_0{fi}.wav")
    for band,(f0,f1) in (("top",(5450,8150)),("bot",(2300,5050))):
        m=render(d,sr,f0,f1,480,44)
        bl=comps(m)
        bl.sort(key=lambda p: min(x for y,x in p))
        print(f"##### file {fi} {band}: {len(bl)} blobs")
        for pts in bl:
            ys=[p[0] for p in pts]; xs=[p[1] for p in pts]
            y0,y1,x0,x1=min(ys),max(ys),min(xs),max(xs)
            sub=np.zeros((y1-y0+1,x1-x0+1))
            for y,x in pts: sub[y-y0,x-x0]=1
            sn=norm_img(sub,48)
            if sn is None: continue
            results=[]
            for fn,tl in TM.items():
                best=[]
                for ch,tmpl in tl.items():
                    inter=(sn*tmpl).sum(); uni=((sn+tmpl)>0).sum()
                    best.append((inter/uni if uni else 0, ch))
                best.sort(reverse=True)
                if best: results.append((best[0][0], fn, best[:4]))
            results.sort(key=lambda t:-t[0])
            print(f" blob x={x0}-{x1} w={x1-x0+1} h={y1-y0+1}: " + " | ".join(f"{f.split('.')[0][:12]}:{''.join(c for _,c in b)}" for sc,f,b in results[:3]))
