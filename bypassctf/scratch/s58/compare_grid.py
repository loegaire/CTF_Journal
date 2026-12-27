from PIL import Image, ImageDraw

files = [
    ('challenge', '/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', None),
    ('nyt', '/tmp/cand_nyt.jpg', None),
    ('cloudfront', '/tmp/cand_cloudfront.jpg', None),
    ('imgur', '/tmp/cand_imgur.jpg', None),
]
tiles = []
H = 500
for label, p, _ in files:
    im = Image.open(p).convert('RGB')
    im.thumbnail((H * 2, H))
    canvas = Image.new('RGB', (im.width, H + 30), 'white')
    canvas.paste(im, (0, 30))
    d = ImageDraw.Draw(canvas)
    d.text((5, 5), label, fill='red')
    tiles.append(canvas)
W = sum(t.width for t in tiles) + 20 * (len(tiles) - 1)
out = Image.new('RGB', (W, H + 30), 'white')
x = 0
for t in tiles:
    out.paste(t, (x, 0)); x += t.width + 20
out.save('/tmp/ch70_compare.png')
print(out.size)
