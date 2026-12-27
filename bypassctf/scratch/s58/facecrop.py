from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg').convert('RGB')
w, h = im.size
# face crop (center-ish)
c = im.crop((30, 30, w - 30, h - 30))
c = c.resize((c.width * 3, c.height * 3))
c.save('/tmp/ch58_face.jpg', quality=92)
print(c.size)
