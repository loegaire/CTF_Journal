import sys, numpy as np
from PIL import Image
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from s56_lines import load, render

for fi in (1,2,3):
    d,sr=load(f'/home/thinh/ctf/bypassctf/artifacts/56/Transmission_0{fi}.wav')
    for band,(f0,f1) in (('top',(5450,8150)),('bot',(2300,5050))):
        m=render(d,sr,f0,f1,480,44).astype(np.uint8)*255
        img=Image.fromarray(m).resize((1440,132), Image.BILINEAR)
        img.save(f'/home/thinh/ctf/bypassctf/scratch/56_mask_{fi}_{band}.png')
print('saved')
