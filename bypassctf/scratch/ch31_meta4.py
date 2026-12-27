import json
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch31_meta.json'))
for k, v in j.items():
    if k == "calibration":
        print(k, ": list", len(v))
    elif isinstance(v, (list, dict)):
        print(k, ":", json.dumps(v)[:1500])
    else:
        print(k, ":", v)
