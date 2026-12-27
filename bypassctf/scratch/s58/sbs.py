from PIL import Image
a = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg').resize((486, 608))
b = Image.open('/tmp/cand_nyt.jpg')
b = b.resize((int(b.width * 608 / b.height), 608))
c = Image.new('RGB', (a.width + b.width + 10, 608), 'white')
c.paste(a, (0, 0)); c.paste(b, (a.width + 10, 0))
c.save('/tmp/side_by_side.png')
print(c.size)
