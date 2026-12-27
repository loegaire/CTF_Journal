import json, base64, pickle
import numpy as np

j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
c = j["cases"][1]
tiles = {}
for o in c["observations"]:
    nm = o.get("name", "")
    if nm.startswith("tiles/"):
        tid = nm.split("/")[-1].rsplit(".ppm", 1)[0]
        raw = base64.b64decode(o["base64"])
        tiles[tid] = raw

def parse_ppm(raw):
    # parse P6 header tokens
    pos = 0
    toks = []
    while len(toks) < 4:
        while pos < len(raw) and raw[pos:pos+1].isspace():
            pos += 1
        if raw[pos:pos+1] == b"#":
            while raw[pos:pos+1] not in (b"\n", b""):
                pos += 1
            continue
        st = pos
        while pos < len(raw) and not raw[pos:pos+1].isspace():
            pos += 1
        toks.append(raw[st:pos])
    pos += 1
    magic = toks[0]; w = int(toks[1]); h = int(toks[2]); mx = int(toks[3])
    data = raw[pos:pos + w * h * 3]
    arr = np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)
    return arr

T = {}
for tid, raw in tiles.items():
    a = parse_ppm(raw)
    T[tid] = a
print("n tiles:", len(T))
sizes = {str(a.shape) for a in T.values()}
print("shapes:", sizes)
pickle.dump(T, open('/home/thinh/ctf/bypassctf/scratch/ch27_tiles.pkl', 'wb'))
# check dark edges
def edges_of(img):
    # img 24x24x3 -> 4 edges of 22 non-corner pixels read clockwise
    top = img[0, 1:-1]
    right = img[1:-1, -1]
    bottom = img[-1, 1:-1][::-1]
    left = img[1:-1, 0][::-1]
    return [top, right, bottom, left]

ndark = []
for tid, a in T.items():
    es = edges_of(a)
    d = [int((e.max(axis=1) <= 6).all()) for e in es]
    ndark.append(sum(d))
import collections
print("dark edges per tile dist:", collections.Counter(ndark))
