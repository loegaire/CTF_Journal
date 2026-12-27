import torch, glob, os
import numpy as np
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
model_id='Qwen/Qwen2-VL-2B-Instruct'
proc=AutoProcessor.from_pretrained(model_id)
model=Qwen2VLForConditionalGeneration.from_pretrained(model_id, torch_dtype=torch.bfloat16).to('cuda')
model.eval()
def ask(im, prompt):
    messages=[{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
    text=proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[text], images=[im], return_tensors='pt').to('cuda')
    with torch.no_grad():
        out=model.generate(**inputs, max_new_tokens=8, do_sample=False)
    return proc.decode(out[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
prompt="This image shows one large stylized distractor-free letter or digit (or symbol) on a black background, from a decorative stencil-like typeface. Identify it. Reply with only that single character."
import json
u_crops=[('u1',0.45,2.35),('u2',2.50,4.08),('u3',4.05,5.85),('u4',5.75,7.55),('u5',7.55,9.42),('u6',9.35,11.2),('u7',11.05,12.15),('u8',12.30,12.85),('u9',12.90,14.65),('u10',15.0,16.5),('u11',16.65,18.55),('u12',18.40,19.9),('u13',19.9,20.7),('u14',20.9,21.65),('u15',21.7,22.8),('u16',22.9,23.45),('u17',23.5,25.2),('u18',25.25,26.9),('u19',27.05,28.85)]
l_crops=[('l1',0.75,2.05),('l2',2.05,3.35),('l3',3.95,5.75),('l4',5.78,7.48),('l5',7.48,9.42),('l6',9.38,11.25),('l7',11.22,12.88),('l8',12.80,14.25),('l9',14.15,14.68),('l10',14.65,16.32),('l11',16.30,17.95),('l12',18.05,20.0)]
for band,crops in [('U',u_crops),('L',l_crops)]:
    print('=== band',band, flush=True)
    for name,s,e in crops:
        p=f'scratch/56/glyphimg_{name}.png'
        im=Image.open(p).convert('RGB')
        r1=ask(im,prompt)
        r2=ask(im,"What single character is shown? Reply with only the character.")
        print(name,repr(r1),repr(r2),flush=True)
