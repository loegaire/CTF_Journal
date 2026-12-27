from PIL import Image
im=Image.open("/home/thinh/ctf/bypassctf/artifacts/openfiles/64_The_Brick_Tax.png").convert("L")
W,H=im.size
px=im.load()
vals=[]
for y in range(270,1630,10):
    m=sum(px[x,y] for x in range(0,W,7))/(W//7)
    vals.append(round(m))
print('row means middle:')
print(' '.join(map(str,vals)))
# column means
cols=[]
for x in range(0,W,10):
    m=sum(px[x,y] for y in range(270,1630,7))/((1630-270)//7)
    cols.append(round(m))
print('col means middle:')
print(' '.join(map(str,cols)))
