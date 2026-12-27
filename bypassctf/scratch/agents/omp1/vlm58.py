import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
path="/home/thinh/.cache/huggingface/hub/models--Qwen--Qwen2-VL-2B-Instruct/snapshots/1860c46f12b7449d0f5b426a7474ab715342bc65"
model=Qwen2VLForConditionalGeneration.from_pretrained(path, torch_dtype=torch.float16, device_map="cuda")
proc=AutoProcessor.from_pretrained(path, min_pixels=256*28*28, max_pixels=1024*28*28)
def ask(img, q):
    msgs=[{"role":"user","content":[{"type":"image"},{"type":"text","text":q}]}]
    txt=proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    inputs=proc(text=[txt], images=[img], return_tensors="pt").to("cuda")
    out=model.generate(**inputs, max_new_tokens=350)
    return proc.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
img=Image.open("artifacts/extracted/58/unknown_img.jpeg").convert("RGB").resize((729,912), Image.LANCZOS)
qs=[
 "Describe the central object, its material, color, and the background in detail. Is it a statue, a person, or a monument?",
 "Could this be a well-known photograph or a famous sculpture? Name any specific artwork, museum, or country it resembles. Look for distinctive features like a head on a pedestal, red or yellow objects, glass barriers.",
 "Is there any writing, sign, or emblem? What colors dominate? Is the setting outdoor or indoor?",
]
for q in qs:
    print("Q:", q)
    print("A:", ask(img,q))
    print()
