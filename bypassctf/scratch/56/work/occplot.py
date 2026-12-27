import numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/56/work')
from ruler import load, band

def make(order,f0,f1,prefix,chunk=1820,rowscale=2.0):
    xs=[load(int(c)) for c in order]
    A=band(np.concatenate(xs),f0=f0,f1=f1)
    img=(np.clip(A,0,1).T[::-1]*255).astype(np.uint8)
    im=Image.fromarray(img)
    im=im.resize((im.width,int(im.height*rowscale)),Image.LANCZOS)
    W,H=im.size
    occ=(A>0.35).mean(axis=1)
    acc=np.zeros_like(occ); 
    for i in range(1,len(occ)):
        acc[i]=acc[i-1]*0.99+occ[i]*(0.01)
    # use plain smoothed
    k=np.ones(21)/21; sm=np.convolve(occ,k,'same')
    PH=140
    canvas=Image.new('L',(W,H+30+PH),0)
    canvas.paste(im,(0,30))
    d=ImageDraw.Draw(canvas)
    for x in range(0,W,250):
        d.line([(x,20),(x,30)],fill=255)
        d.text((x+3,2),str(x),fill=255)
    # curve
    for x in range(W):
        v=sm[x]/max(sm.max(),1e-9)
        h=int(v*PH)
        d.line([(x,H+30+PH-1),(x,H+30+PH-1-h)],fill=255)
    # threshold line at 0.08
    thr=0.08/max(sm.max(),1e-9)
    y=H+30+PH-1-int(thr*PH)
    d.line([(0,y),(W,y)],fill=128)
    n=(W+chunk-1)//chunk
    for i in range(n):
        c=canvas.crop((i*chunk,0,min(W,(i+1)*chunk),canvas.height))
        c.save(f'{prefix}_{i}.png')
        print(f'{prefix}_{i}.png',c.size)
if __name__=='__main__':
    make(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4])
