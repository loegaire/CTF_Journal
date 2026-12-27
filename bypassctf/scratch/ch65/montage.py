from PIL import Image

names = ['frame_0', 'frame_1', 'frame_2', 'frame_9', 'frame_10', 'frame_20', 'frame_50', 'frame_128']
tiles = [Image.open(f'/home/thinh/ctf/bypassctf/scratch/ch65/{n}.png') for n in names]
w, h = tiles[0].size
out = Image.new('RGB', (w * 2, h * 4), 'white')
for i, t in enumerate(tiles):
    out.paste(t, ((i % 2) * w, (i // 2) * h))
out.save('/tmp/ch65_montage.png')
print(out.size)
