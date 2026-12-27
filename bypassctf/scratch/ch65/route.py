from PIL import Image, ImageDraw
import struct

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
i = 8; delays = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        delays.append(dn)
    i += 12 + ln
vals = delays[9:]
W, H = 1200, 500
im = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(im)
pts = [(20 + k * 9.5, 460 - v * 9) for k, v in enumerate(vals)]
d.line(pts, fill='black', width=2)
for k, (x, y) in enumerate(pts):
    d.ellipse([x-3, y-3, x+3, y+3], fill='red')
im.save('/tmp/ch65_route.png')
print("saved", im.size)
