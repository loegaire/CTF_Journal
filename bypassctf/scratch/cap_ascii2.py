from PIL import Image
import numpy as np
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s3cap.png.x4.png').convert('L')
arr = np.array(im)
print(im.size)
# downscale by 4 averaging to original res then print with 3 thresholds combined
small = arr.reshape(arr.shape[0] // 4, 4, arr.shape[1] // 4, 4).mean(axis=(1, 3))
for r in range(small.shape[0]):
    print("".join("#" if v < 128 else ("+" if v < 190 else ".") for v in small[r]))
