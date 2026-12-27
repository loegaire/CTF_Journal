from PIL import Image, ImageSequence
import numpy as np, struct

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('L')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
strip = arr[:, 128:392, 64:136]
# delay values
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

# For strip frames (indices 9..128), compute row profile and find peaks
prof = strip[9:].mean(axis=2)  # (120, 264)
for k in range(5):
    pr = prof[k]
    # smooth
    sm = np.convolve(pr, np.ones(5)/5, mode='same')
    # top 5 peaks (local maxima)
    idx = np.argsort(-sm)[:10]
    print(k, "delay", delays[9 + k], "top peaks y:", sorted(idx.tolist()))
