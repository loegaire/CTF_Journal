import json
d = open('/home/thinh/ctf/bypassctf/artifacts/fedra.img', 'rb').read()
dec = json.JSONDecoder()
obj, end = dec.raw_decode(d[16:].decode('latin1'))
print("json end offset:", 16 + end, "header u32s:", int.from_bytes(d[8:12], 'little'), int.from_bytes(d[12:16], 'little'))
print(json.dumps(obj, indent=1)[:8000])
open('/home/thinh/ctf/bypassctf/scratch/ch31_meta.json', 'w').write(json.dumps(obj))
