from PIL import Image
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
print(im.size)
im.save('/home/thinh/ctf/bypassctf/scratch/jackson_view.png')
plates = [[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]]
for k, (x, y, w, h) in enumerate(plates):
    c = im.crop((x - 20, y - 20, x + w + 20, y + h + 20)).resize(((w + 40) * 6, (h + 40) * 6), Image.LANCZOS)
    c.save(f'/home/thinh/ctf/bypassctf/scratch/jp_plate{k}.png')
print("crops saved")
