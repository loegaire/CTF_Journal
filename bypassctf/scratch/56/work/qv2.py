import torch, sys
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
mid='Qwen/Qwen2-VL-2B-Instruct'
proc=AutoProcessor.from_pretrained(mid)
model=Qwen2VLForConditionalGeneration.from_pretrained(mid, torch_dtype=torch.bfloat16, attn_implementation='sdpa').to('cuda')
model.eval()
def ask(im, prompt, maxtok=40):
    messages=[{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
    text=proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[text], images=[im], return_tensors='pt').to('cuda')
    with torch.no_grad():
        out=model.generate(**inputs, max_new_tokens=maxtok, do_sample=False)
    return proc.decode(out[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
p="The image contains large stylized text (decorative western font) drawn in white on a black noisy background. Transcribe the characters you see, left to right. Give only the characters."
for f in ['LGT_0.png','LGT_1.png','LGT_2.png','LGB_0.png','LGB_1.png','st2_0.png','st2_3.png','st2_5.png','st2_7.png','sb2_2.png','sb2_3.png']:
    im=Image.open(f).convert('RGB')
    print(f, '->', repr(ask(im,p)), flush=True)
