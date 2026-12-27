from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg').convert('RGB')
w, h = im.size
crops = {
    'tl': (0, 0, 110, 110),
    'tr': (w - 110, 0, w, 110),
    'bl': (0, h - 110, 110, h),
    'br': (w - 110, h - 110, w, h),
    'bottom': (0, h - 70, w, h),
    'top': (0, 0, w, 70),
}
tiles = []
for k, box in crops.items():
    c = im.crop(box)
    c = c.resize((c.width * 5, c.height * 5))
    tiles.append((k, c))
# make grid 3x2
W = max(t.width for _, t in tiles) * 3 + 20
H = max(t.height for _, t in tiles) * 2 + 20
out = Image.new('RGB', (W, H), 'white')
for i, (k, t) in enumerate(tiles):
    x = (i % 3) * (t.width + 10)
    y = (i // 3) * (t.height + 10)
    out.paste(t, (x, y))
out.save('/tmp/ch58_corners.png')
print(out.size)
