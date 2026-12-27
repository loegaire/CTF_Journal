from PIL import Image
import numpy as np
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s3cap.png').convert('L')
arr = np.array(im)
print(im.size, arr.min(), arr.max())
for r in range(arr.shape[0]):
    print("".join("#" if v < 128 else "." for v in arr[r]))
