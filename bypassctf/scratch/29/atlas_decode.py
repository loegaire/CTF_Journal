from PIL import Image
import numpy as np
from collections import Counter

im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
INK = np.array((22,35,40)); AX,AY,ACS,N = 35,90,10,96
cnt = Counter()
cell_glyphs = {}
for r in range(N):
    for c in range(N):
        sub = im[AY+r*ACS+1:AY+r*ACS+8, AX+c*ACS+1:AX+c*ACS+9]
        g = ((np.abs(sub - INK).sum(axis=2)) <= 60).astype(np.uint8)
        kb = g.tobytes(); cnt[kb]+=1; cell_glyphs[(r,c)]=kb
items = sorted(cnt.items(), key=lambda kv:-kv[1])
bitmaps = [np.frombuffer(kb,dtype=np.uint8).reshape(7,8) for kb,_ in items]

# map ids to chars after visual identification
id2char = {
 0:'O',1:'I',2:'K',3:'A',4:'7',5:'J',6:'V',7:'W',
 8:'L',9:'B',10:'G',11:'4',12:'T',13:'E',14:'X',15:'S',
 16:'5',17:'Q',18:'U',19:'F',20:'M',21:'Y',22:'N',23:'P',
 24:'R',25:'3',26:'D',27:'Z',28:'H',29:'2',30:'C',31:'6'}
key2char = {kb: id2char[i] for i,kb in enumerate([kb for kb,_ in items])}
rows=[]
for r in range(N):
    s=''.join(key2char[cell_glyphs[(r,c)]] for c in range(N))
    rows.append(s)
open('atlas_chars.txt','w').write('\n'.join(rows)+'\n')
for r in range(0,12):
    print(f"{r:02d} {rows[r]}")
print('...')
print("full charset:", ''.join(sorted(set(''.join(rows)))))
