import torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
mid='microsoft/trocr-base-printed'
proc=TrOCRProcessor.from_pretrained(mid)
model=VisionEncoderDecoderModel.from_pretrained(mid).to('cuda').eval()
for f in ['LGT_0.png','LGT_1.png','LGT_2.png','LGB_0.png','LGB_1.png','TOP_123_ov.png','BOT_123_ov.png']:
    im=Image.open(f).convert('RGB')
    pv=proc(im, return_tensors='pt').pixel_values.to('cuda')
    with torch.no_grad():
        out=model.generate(pv, max_new_tokens=40)
    print(f,'->',repr(proc.batch_decode(out, skip_special_tokens=True)[0]), flush=True)
