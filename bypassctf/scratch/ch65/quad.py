from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/scratch/ch65/median.png')
w, h = im.size
print(im.size)
# quadrants at larger size
for name, box in {'tl': (0, 0, w//2, h//2), 'tr': (w//2, 0, w, h//2), 'bl': (0, h//2, w//2, h), 'br': (w//2, h//2, w, h)}.items():
    c = im.crop(box)
    c.save(f'/tmp/ch65_med_{name}.png')
    print(name, c.size)
