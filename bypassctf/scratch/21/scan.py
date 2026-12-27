import re, struct, collections
d=open('/home/thinh/ctf/bypassctf/artifacts/21/Ashen_Testament.img','rb').read()
N=len(d)//512
known=(b'PLX4',b'PLF2',b'HIX2',b'CLK2',b'ASHN',b'PLV4')
unk=[i for i in range(N) if d[i*512:i*512+4] not in known]
print("unknown sectors:",len(unk))
# look for ascii strings >=6 in whole image
strs=re.findall(rb'[\x20-\x7e]{6,}', d)
print("ascii strings:", len(strs))
for s in strs[:80]:
    print(len(s), s[:120])
