import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import glob
mp=glob.glob("/home/thinh/.cache/huggingface/hub/models--openai--clip-vit-base-patch32/snapshots/*")[0]
model=CLIPModel.from_pretrained(mp).to("cuda").eval()
proc=CLIPProcessor.from_pretrained(mp)
img=Image.open("artifacts/extracted/58/unknown_img.jpeg").convert("RGB")
texts=[
 "a museum photograph of a stone head sculpture on a pedestal",
 "a Moai statue from Easter Island",
 "a Buddha head sculpture from Gandhara",
 "a Terracotta Army warrior statue",
 "an ancient Egyptian pharaoh bust",
 "a bronze Sanxingdui mask",
 "a Chinese bronze head sculpture in a museum",
 "a Mesoamerican Olmec colossal head",
 "a classical Roman marble bust",
 "a medieval stone gargoyle head",
 "a statue in the British Museum",
 "a statue in the National Museum of China",
 "a statue in the Iraq Museum",
 "a statue in the Mosul Museum",
 "a statue in the Kabul Museum",
 "a statue in the Palmyra museum",
 "a person wearing a mask",
 "a photo of a real person's face",
 "a painting of a face",
 "a carved wooden mask",
 "a wooden totem pole carving",
 "a Buddhist statue in a temple",
 "a monument in a city square",
 "a sculpture at an exhibition with glass windows",
 "a sculpture head with a crown",
 "a statue of a deity with a fierce expression",
]
inp=proc(text=texts, images=img, return_tensors="pt", padding=True).to("cuda")
with torch.no_grad():
    logits=model(**inp).logits_per_image.softmax(dim=1)[0]
for t,v in sorted(zip(texts,logits.tolist()), key=lambda x:-x[1]):
    print(f"{v:.3f} {t}")
