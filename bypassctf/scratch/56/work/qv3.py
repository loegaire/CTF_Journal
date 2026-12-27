import torch
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
mid='Qwen/Qwen2-VL-2B-Instruct'
proc=AutoProcessor.from_pretrained(mid)
model=Qwen2VLForConditionalGeneration.from_pretrained(mid, torch_dtype=torch.bfloat16, attn_implementation='sdpa').to('cuda').eval()
def ask(im, prompt, maxtok=30):
    messages=[{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
    text=proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[text], images=[im], return_tensors='pt').to('cuda')
    with torch.no_grad():
        out=model.generate(**inputs, max_new_tokens=maxtok, do_sample=False)
    return proc.decode(out[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True).strip()
p="This is a spectrogram of a radio transmission with stylized capital letters drawn in a decorative font. The first word is BYPASS. Transcribe ALL the characters on this line exactly, left to right, with no explanation."
for f in ['LGT_0.png','LGT_1.png','LGT_2.png','LGB_0.png','LGB_1.png']:
    im=Image.open(f).convert('RGB')
    print(f,'->',repr(ask(im,p)), flush=True)
p2="Stylized decorative capital letters on black. Read them left to right and output only the letters."
for f in ['n4096_T7_T10.png']:
    im=Image.open(f).convert('RGB')
    print(f,'->',repr(ask(im,p2)), flush=True)
