from PIL import Image, ImageDraw

files = [('challenge', '/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg'),
         ('cms_1b7204', '/tmp/cms_imgs/1b7204f4.jpg'),
         ('cms_cb06e7b8', '/tmp/cms_imgs/cb06e7b8.jpg')]
H = 500
tiles = []
for lab, p in files:
    im = Image.open(p).convert('RGB')
    im.thumbnail((H, H))
    c = Image.new('RGB', (im.width, H + 24), 'white')
    c.paste(im, (0, 24))
    ImageDraw.Draw(c).text((4, 4), lab, fill='red')
    tiles.append(c)
W = sum(t.width for t in tiles) + 16 * (len(tiles) - 1)
out = Image.new('RGB', (W, H + 24), 'white')
x = 0
for t in tiles:
    out.paste(t, (x, 0)); x += t.width + 16
out.save('/tmp/ch58_cms_cmp.png')
print(out.size)
