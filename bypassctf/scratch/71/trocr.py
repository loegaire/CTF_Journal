import sys, torch
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
model_id=sys.argv[1] if len(sys.argv)>1 else 'microsoft/trocr-base-printed'
proc=TrOCRProcessor.from_pretrained(model_id)
model=VisionEncoderDecoderModel.from_pretrained(model_id)
model.eval()
if torch.cuda.is_available(): model=model.cuda()
for p in sys.argv[2:]:
    im=Image.open(p).convert('RGB')
    pv=proc(images=im, return_tensors='pt').pixel_values
    if torch.cuda.is_available(): pv=pv.cuda()
    with torch.no_grad():
        ids=model.generate(pv, max_new_tokens=40)
    print(p, '->', repr(proc.batch_decode(ids, skip_special_tokens=True)[0]))
