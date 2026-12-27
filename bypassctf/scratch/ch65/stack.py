from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = []
for f in ImageSequence.Iterator(im):
    frames.append(np.array(f.convert('RGB')))
print("frames", len(frames), frames[0].shape)
arr = np.stack(frames).astype(np.float32)
print("arr", arr.shape)
out = '/home/thinh/ctf/bypassctf/scratch/ch65'
import os
os.makedirs(out, exist_ok=True)
med = np.median(arr, axis=0).astype(np.uint8)
mean = arr.mean(axis=0).astype(np.uint8)
mn = arr.min(axis=0).astype(np.uint8)
mx = arr.max(axis=0).astype(np.uint8)
std = arr.std(axis=0)
Image.fromarray(med).save(f'{out}/median.png')
Image.fromarray(mean).save(f'{out}/mean.png')
Image.fromarray(mn).save(f'{out}/min.png')
Image.fromarray(mx).save(f'{out}/max.png')
Image.fromarray(np.clip(std * 4, 0, 255).astype(np.uint8)).save(f'{out}/std.png')
print("saved stacks; std mean", float(std.mean()), "max", float(std.max()))
