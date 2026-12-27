import re,json,base64,hashlib
from collections import Counter
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_058.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={e['name']:e['json'] if 'json' in e else e for e in obj}
card=d['card.json']; cap=base64.b64decode([e['base64'] for e in obj if e['name']=='capture.bin'][0])
print("card keys",card.keys(),"calib",len(card['calibration']),"faults",card['faults'],"size",card['size'],"sha",card['archive_sha256'],"initfb",card['initial_feedback'],"cap len",len(cap))
cal=card['calibration']
best=[]
for a in range(1,256,2):
    for b in range(256):
        cnt=sum(1 for x,y in cal if (a*x+b)%256==y)
        best.append((cnt,a,b))
best.sort(reverse=True)
print("top affine",best[:10])
cnt,a,b=best[0]
print("chosen a,b",a,b,"matches",cnt,"expected",len(cal)-card['faults'])
# invert stream
ainv=pow(a,-1,256)
prev=card['initial_feedback']
out=bytearray()
for i,E in enumerate(cap):
    x=((E-b)*ainv)%256
    O=x^prev
    out.append(O)
    prev=E  # previous encoded byte
print("reconstructed len",len(out),"sha",hashlib.sha256(bytes(out[:card['size']])).hexdigest(),"match",hashlib.sha256(bytes(out[:card['size']])).hexdigest()==card['archive_sha256'])
print("offset256 48",repr(bytes(out[256:256+48])))
open('affine58_answer.txt','wb').write(bytes(out[256:256+48]))
