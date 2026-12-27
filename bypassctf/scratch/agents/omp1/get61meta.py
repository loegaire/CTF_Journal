raw=open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav","rb").read()
i=raw.index(b'{\n  "station"')
depth=0; end=None
for p in range(i,len(raw)):
    c=raw[p]
    if c==0x7b: depth+=1
    elif c==0x7d:
        depth-=1
        if depth==0: end=p+1; break
import json
j=json.loads(raw[i:end])
open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_meta.json","w").write(json.dumps(j,indent=1))
print(json.dumps(j, indent=1)[:5000])
