from PIL import Image, ImageDraw

files = [
    ('challenge', '/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg'),
    ('mabel01', '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_01.jpg'),
    ('mabel02', '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_02.jpg'),
    ('ps9', '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21_PS9).jpg'),
]
H = 600
tiles = []
for label, p in files:
    im = Image.open(p).convert('RGB')
    im.thumbnail((H * 2, H))
    c = Image.new('RGB', (im.width, H + 30), 'white')
    c.paste(im, (0, 30))
    ImageDraw.Draw(c).text((5, 5), label, fill='red')
    tiles.append(c)
W = sum(t.width for t in tiles) + 20 * (len(tiles) - 1)
out = Image.new('RGB', (W, H + 30), 'white')
x = 0
for t in tiles:
    out.paste(t, (x, 0)); x += t.width + 20
out.save('/tmp/ch58_mabel_cmp.png')
print(out.size)
