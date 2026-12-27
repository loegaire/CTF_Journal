from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg').convert('RGB')
w, h = im.size
# top strip, bottom strip, left, right enlarged
top = im.crop((0, 0, w, 60)).resize((w * 4, 240))
bot = im.crop((0, h - 60, w, h)).resize((w * 4, 240))
top.save('/tmp/ch58_top.png'); bot.save('/tmp/ch58_bot.png')
big = im.resize((w * 4, h * 4))
big.save('/tmp/ch58_big.png')
print(im.size, big.size)
