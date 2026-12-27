import torch, sys
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor

dev='cuda'
name='Qwen/Qwen2-VL-2B-Instruct'
proc=AutoProcessor.from_pretrained(name, min_pixels=256*28*28, max_pixels=1024*28*28)
model=Qwen2VLForConditionalGeneration.from_pretrained(name, torch_dtype=torch.float16, device_map='cuda')
model.eval()
prompt=sys.argv[1]
for f in sys.argv[2:]:
    im=Image.open(f).convert('RGB')
    messages=[{'role':'user','content':[{'type':'image'},{'type':'text','text':prompt}]}]
    text=proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inp=proc(text=[text], images=[im], return_tensors='pt').to(dev)
    with torch.no_grad():
        out=model.generate(**inp, max_new_tokens=80, do_sample=False)
    n=inp['input_ids'].shape[1]
    print(f, '->', repr(proc.batch_decode(out[:, n:], skip_special_tokens=True)[0]), flush=True)
