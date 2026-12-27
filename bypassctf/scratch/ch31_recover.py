import pickle, json, hashlib, zlib
from collections import defaultdict

st = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/ch31_parsed.pkl', 'rb'))
recs = st["recs"]; P = st["P"]; M = st["M"]; invP = st["invP"]
meta = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch31_meta.json'))

def to_logical(ph):
    x = ph ^ M
    y = 0
    for i in range(16):
        if (x >> i) & 1:
            y |= 1 << invP[i]
    return y

by_log = defaultdict(list)
for r in recs:
    r["logical"] = to_logical(r["tag"])
    by_log[r["logical"]].append(r)

def get(logical, gen=None, kind=None):
    lst = by_log.get(logical, [])
    out = [r for r in lst if (gen is None or r["gen"] == gen) and (kind is None or r["kind"] == kind) and r["crc_ok"]]
    return out

def sha(b):
    return hashlib.sha256(b).hexdigest()

# root
root_log, root_gen, root_sha = meta["root"][0]
print("root ref:", root_log, root_gen, root_sha[:16])
cand = get(root_log, gen=root_gen)
print("root candidates:", [(r["i"], r["kind"], r["gen"], sha(r["body"])[:16]) for r in cand])
r0 = cand[0]
assert sha(r0["body"]) == root_sha
print("root kind:", r0["kind"])
children = json.loads(r0["body"].rstrip(b"\x00").decode())
print("root children:", len(children), children[:2])

# kind 4 children -> kind 3 refs
k3refs = []
for ref in children:
    lg, gn, sh = ref
    cs = get(lg, gen=gn)
    if not cs:
        print("MISSING kind4 for", ref)
        continue
    r4 = cs[0]
    if sha(r4["body"]) != sh:
        print("SHA mismatch for", ref, sha(r4["body"])[:12], sh[:12])
        continue
    k3refs.extend(json.loads(r4["body"].rstrip(b"\x00").decode()))
print("kind3 refs:", len(k3refs), k3refs[:2])

extents = []
for ref in k3refs:
    lg, gn, sh = ref
    cs = get(lg, gen=gn)
    if not cs:
        print("MISSING kind3", ref); continue
    r3 = cs[0]
    if sha(r3["body"]) != sh:
        print("SHA mismatch kind3", ref); continue
    extents.extend(json.loads(r3["body"].rstrip(b"\x00").decode()))
print("total extents:", len(extents))
extents.sort(key=lambda e: e["extent"])
print("extent range:", extents[0]["extent"], extents[-1]["extent"])
print("extent0:", extents[0])
json.dump(extents, open('/home/thinh/ctf/bypassctf/scratch/ch31_extents.json', 'w'))

# check extents contiguity
nums = [e["extent"] for e in extents]
print("dupes?", len(nums) != len(set(nums)), "min/max", min(nums), max(nums))

# resolve lanes
buf = bytearray()
bad = 0
for e in extents:
    g = e["generation"]
    lanes = []
    missing = []
    for i, lg in enumerate(e["lanes"]):
        cs = get(lg, gen=g, kind=1)
        if cs:
            lanes.append(cs[0]["body"])
        else:
            lanes.append(None); missing.append(i)
    if len(missing) > 1:
        print("extent", e["extent"], "missing lanes", missing)
        bad += 1
        continue
    if missing:
        # parity recovery
        pc = get(e["parity"], gen=g, kind=2)
        if not pc:
            print("extent", e["extent"], "parity missing too")
            bad += 1; continue
        par = pc[0]["body"]
        mi = missing[0]
        rec = bytearray(par)
        for j, blk in enumerate(lanes):
            if j == mi or blk is None:
                continue
            for k in range(1024):
                rec[k] ^= blk[k]
        lanes[mi] = bytes(rec)
    cat = b"".join(lanes)
    if sha(cat) != e["digest"]:
        print("extent", e["extent"], "digest mismatch")
        bad += 1
    buf.extend(cat)
print("total bytes", len(buf), "bad extents", bad)
print("compressed_length", meta["compressed_length"])
trunc = bytes(buf[:meta["compressed_length"]])
print("trunc sha ok?", sha(trunc) == meta["archive_sha256"])
try:
    arc = zlib.decompress(trunc)
    print("inflated", len(arc), "sha", sha(arc))
    open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'wb').write(arc)
except Exception as ex:
    print("zlib fail", ex)
