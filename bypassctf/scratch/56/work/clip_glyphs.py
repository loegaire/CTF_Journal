import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
mid='openai/clip-vit-base-patch32'
proc=CLIPProcessor.from_pretrained(mid)
model=CLIPModel.from_pretrained(mid).to('cuda').eval()
labels=[c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789']
texts=[f"a single letter {c} printed in a decorative western display font, white on black" for c in labels]
with torch.no_grad():
    tin=proc(text=texts, return_tensors='pt', padding=True).to('cuda')
    temb=model.get_text_features(**tin); temb=temb/temb.norm(dim=-1,keepdim=True)
files=['z_T1.png','z_T2.png','z_T3.png','z_T4.png','z_T5.png','z_T7.png','z_T8.png','z_T9.png','z_T10.png','z_T11.png','z_T12.png','z_T15.png','z_B6.png','z_B7.png']
for f in files:
    im=Image.open(f).convert('RGB')
    with torch.no_grad():
        iin=proc(images=im, return_tensors='pt').to('cuda')
        iemb=model.get_image_features(**iin); iemb=iemb/iemb.norm(dim=-1,keepdim=True)
    sim=(iemb@temb.T)[0]
    top=sim.topk(5)
    print(f, [(labels[i], round(float(v),3)) for v,i in zip(top.values, top.indices)], flush=True)
