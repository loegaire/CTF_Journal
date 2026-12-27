from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/artifacts/ch88/somewhere.png').convert('RGB')
w, h = im.size
# 2x2 crops upscaled 3x
for name, box in {
    'q_tl': (0, 0, w // 2, h // 2),
    'q_tr': (w // 2, 0, w, h // 2),
    'q_bl': (0, h // 2, w // 2, h),
    'q_br': (w // 2, h // 2, w, h),
}.items():
    c = im.crop(box)
    c = c.resize((c.width * 3, c.height * 3))
    c.save(f'/tmp/ch88_{name}.png')
    print(name, c.size)
