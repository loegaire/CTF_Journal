import json
d = open('/home/thinh/ctf/bypassctf/artifacts/winter_protocol.txt').read()
print("lines:", d.count(chr(10)) + 1, "first 200:", repr(d[:200]))
first_line_end = d.index("\n")
j = json.loads(d[:first_line_end])
print("top keys:", list(j.keys()))
for k, v in j.items():
    if k == "layers":
        print("layers:", len(v), "example layer0:", json.dumps(v[0]), "layer1:", json.dumps(v[1])[:200])
    elif isinstance(v, (list, dict)):
        s = json.dumps(v)
        print(k, ":", len(s), s[:300])
    else:
        print(k, ":", str(v)[:300])
lines = d[first_line_end + 1:].strip().split("\n")
print("n lines:", len(lines), "line0:", lines[0][:120], "line1:", lines[1][:120])
