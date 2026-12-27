from PIL import Image
for fi in (1,2,3):
    for band in ('top','bot'):
        im=Image.open(f'/home/thinh/ctf/bypassctf/scratch/56_mask_{fi}_{band}.png')  # 1440x132
        W,H=im.size
        for side,(a,b) in (('L',(0,W//2)),('R',(W//2,W))):
            c=im.crop((a,0,b,H))
            c=c.resize((1400, int(H*1400/(W//2))), Image.LANCZOS)
            c.save(f'/home/thinh/ctf/bypassctf/scratch/56_mask_{fi}_{band}_{side}.png')
print('ok')
