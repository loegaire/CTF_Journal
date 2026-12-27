from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg').convert('RGB')
im2 = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
im2.save('/tmp/ch58_up3.jpg', quality=95)
print(im2.size)
