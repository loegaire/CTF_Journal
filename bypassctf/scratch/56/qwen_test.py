import torch, sys, glob
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
model_id='Qwen/Qwen2-VL-2B-Instruct'
print('loading processor...', flush=True)
proc=AutoProcessor.from_pretrained(model_id)
print('loading model...', flush=True)
model=Qwen2VLForConditionalGeneration.from_pretrained(model_id, torch_dtype=torch.bfloat16)
model=model.to('cuda')
model.eval()
print('model loaded', flush=True)
def ask(path, prompt):
    im=Image.open(path).convert('RGB')
    messages=[{"role":"user","content":[{"type":"image"},{"type":"text","text":prompt}]}]
    text=proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[text], images=[im], return_tensors='pt').to('cuda')
    with torch.no_grad():
        out=model.generate(**inputs, max_new_tokens=60, do_sample=False)
    trimmed=out[0][inputs['input_ids'].shape[1]:]
    return proc.decode(trimmed, skip_special_tokens=True)
prompt=("This image is a spectrogram showing large stylized stencil-like letters on a black background, left to right. "
        "Carefully read the letters and transcribe them exactly in order. Reply with only the transcription.")
for path in sys.argv[1:]:
    try:
        print('===',path, flush=True)
        print(repr(ask(path, prompt)), flush=True)
    except Exception as e:
        print('ERR',e, flush=True)
