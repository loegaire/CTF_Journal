import torch, sys
from PIL import Image, ImageOps
from transformers import TrOCRProcessor, VisionEncoderDecoderModel

dev='cuda' if torch.cuda.is_available() else 'cpu'
for name in ['microsoft/trocr-base-printed']:
    proc=TrOCRProcessor.from_pretrained(name)
    model=VisionEncoderDecoderModel.from_pretrained(name).to(dev)
    model.eval()
    files=sys.argv[1:]
    for f in files:
        im=Image.open(f).convert('L')
        # invert to dark text on white, add white border
        im=ImageOps.invert(im)
        im=ImageOps.expand(im, border=40, fill=255)
        im=im.convert('RGB')
        px=proc(images=im, return_tensors='pt').pixel_values.to(dev)
        with torch.no_grad():
            out=model.generate(px, max_new_tokens=64)
        txt=proc.batch_decode(out, skip_special_tokens=True)[0]
        print(f, '->', repr(txt), flush=True)
