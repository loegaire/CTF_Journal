from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/artifacts/ch70/you_cant_find.png').convert('RGB')
w, h = im.size
for name, box in {'tl': (0, 0, w//2, h//2), 'tr': (w//2, 0, w, h//2), 'bl': (0, h//2, w//2, h), 'br': (w//2, h//2, w, h)}.items():
    c = im.crop(box)
    c = c.resize((c.width * 2, c.height * 2))
    c.save(f'/tmp/ch70_q_{name}.png')
    print(name, c.size)
