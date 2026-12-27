from PIL import Image
import numpy as np
im=Image.open('artifacts/openfiles/71_wowww.png').convert('L')
W,H=im.size
g=np.array(im.resize((150,58))).astype(float)
CH=" .:-=+*#%@"
print("grayscale 150x58 (dark=space bright=@)")
for y in range(58):
    print("".join(CH[min(9,int(g[y,x]/25.6))] for x in range(150)))
# also column-wise "skyline": for each column, find the highest bright structure boundary
