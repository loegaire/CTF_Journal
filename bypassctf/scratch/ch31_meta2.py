import struct, json
d = open('/home/thinh/ctf/bypassctf/artifacts/fedra.img', 'rb').read()
j = json.loads(d[16:16 + 1383].decode())
print(json.dumps(j, indent=1)[:6000])
open('/home/thinh/ctf/bypassctf/scratch/ch31_meta.json', 'w').write(json.dumps(j))
