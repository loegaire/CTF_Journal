import sys, torch
from transformers import AutoProcessor, AutoModelForImageTextToText
from PIL import Image
model_id = "HuggingFaceTB/SmolVLM-256M-Instruct"
proc = AutoProcessor.from_pretrained(model_id)
model = AutoModelForImageTextToText.from_pretrained(model_id, torch_dtype=torch.float32)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = model.to(device)
prompt_text = sys.argv[1] if sys.argv[1].startswith("PROMPT:") else None
paths = [a for a in sys.argv[1:] if not a.startswith("PROMPT:")]
q = prompt_text[7:] if prompt_text else "Describe this image in detail. What text, signs, locations, or landmarks are visible? Be specific."
for path in paths:
    img = Image.open(path).convert("RGB")
    messages = [{"role":"user","content":[{"type":"image"},{"type":"text","text":q}]}]
    prompt = proc.apply_chat_template(messages, add_generation_prompt=True)
    inputs = proc(text=prompt, images=[img], return_tensors="pt").to(device)
    gen = model.generate(**inputs, max_new_tokens=250, do_sample=False)
    out = proc.batch_decode(gen, skip_special_tokens=True)[0]
    print("=====", path)
    print(out.split("Assistant:")[-1].strip() if "Assistant:" in out else out)
