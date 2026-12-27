import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
path="/home/thinh/.cache/huggingface/hub/models--Qwen--Qwen2-VL-2B-Instruct/snapshots/1860c46f12b7449d0f5b426a7474ab715342bc65"
model=Qwen2VLForConditionalGeneration.from_pretrained(path, torch_dtype=torch.float16, device_map="cuda")
proc=AutoProcessor.from_pretrained(path, min_pixels=256*28*28, max_pixels=1024*28*28)
def ask(imgpath, q):
    img=Image.open(imgpath).convert("RGB")
    msgs=[{"role":"user","content":[{"type":"image"},{"type":"text","text":q}]}]
    txt=proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[txt], images=[img], return_tensors="pt").to("cuda")
    out=model.generate(**inputs, max_new_tokens=300)
    return proc.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
print("TOP:", ask("scratch/agents/omp1/58_top.png", "What is visible in this crop? Describe carefully."))
print("BOTTOM:", ask("scratch/agents/omp1/58_bottom.png", "What is visible in this crop? Describe carefully, including any red/yellow object."))
print("RED:", ask("scratch/agents/omp1/58_red.png", "What is the red/yellow object in this crop? Describe its shape and any text."))
