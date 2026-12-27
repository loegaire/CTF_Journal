from PIL import Image
import numpy as np
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s3cap.png').convert('L')
arr = np.array(im)
print(im.size)
for r in range(arr.shape[0]):
    print("".join("#" if v < 90 else ("+" if v < 180 else " ") for v in arr[r]))
