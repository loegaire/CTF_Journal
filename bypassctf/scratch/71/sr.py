import sys, torch
from PIL import Image
from transformers import Swin2SRForImageSuperResolution, Swin2SRImageProcessor
import numpy as np
src, dst, scale = sys.argv[1], sys.argv[2], sys.argv[3]
model_id=f"caidas/swin2SR-classical-sr-x{scale}-64"
proc=Swin2SRImageProcessor.from_pretrained(model_id)
model=Swin2SRForImageSuperResolution.from_pretrained(model_id)
im=Image.open(src).convert('RGB')
inputs=proc(images=im, return_tensors='pt')
with torch.no_grad():
    out=model(**inputs).reconstruction.data.squeeze().float().cpu().clamp_(0,1).numpy()
out=np.moveaxis(out,0,-1)
out=(out*255).round().astype('uint8')
Image.fromarray(out).save(dst)
print("saved",dst,out.shape)
