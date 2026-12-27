from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/artifacts/ch88/somewhere.png').convert('RGB')
for ang in (90, 270):
    r = im.rotate(ang, expand=True)
    r = r.resize((r.width * 2, r.height * 2))
    r.save(f'/tmp/ch88_rot{ang}.png')
    print(ang, r.size)
