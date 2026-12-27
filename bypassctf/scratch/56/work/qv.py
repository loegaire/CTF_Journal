import torch, sys
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
mid='Qwen/Qwen2-VL-2B-Instruct'
proc=AutoProcessor.from_pretrained(mid)
model=Qwen2VLForConditionalGeneration.from_pretrained(mid, torch_dtype=torch.bfloat16, attn_implementation='sdpa').to('cuda')
model.eval()
def ask(im, prompt, maxtok=60):
    messages=[{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
    text=proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[text], images=[im], return_tensors='pt').to('cuda')
    with torch.no_grad():
        out=model.generate(**inputs, max_new_tokens=maxtok, do_sample=False)
    return proc.decode(out[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
files=['z_T5.png','z_T6.png','z_T7.png','z_T8.png','z_T9.png','z_T10.png','z_T11.png','z_T12.png','z_T13.png','z_T14.png','z_T15.png','z_T16.png','z_B1.png','z_B2.png','z_B3.png','z_B4.png','z_B5.png','z_B6.png','z_B7.png','z_B8.png','z_B9.png','z_B10.png','z_B11.png']
p1="This image shows ONE large decorative letter or digit, isolated on black. The font is a stylized western/circus display font. Identify the single character. Answer with just the character."
for f in files:
    im=Image.open(f).convert('RGB')
    print(f, '->', repr(ask(im,p1,8)), repr(ask(im,'What character is this? Reply with one character only.',6)), flush=True)
