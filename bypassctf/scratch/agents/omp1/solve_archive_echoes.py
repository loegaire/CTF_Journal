#!/usr/bin/env python3
"""43 folio6 cryptogram1: Archive of Echoes: Broken Directory."""
import json, base64, zlib, hashlib, struct

f=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_rec6.bin"))
c1=f["cryptograms"][1]
obs=c1["observations"]
card=[o for o in obs if o["name"]=="directory-card.json"][0]["json"]
frags=[(o["name"], base64.b64decode(o["base64"])) for o in obs if o["name"].startswith("fragments/")]
print("card:", card)
print("fragments:", len(frags))

def try_rev(data, rev):
    if len(data)<8: return None
    p=data[8:]
    if rev=="A":
        parent, ordinal, plen = struct.unpack("<BBH", data[:4])
        crc = struct.unpack("<I", data[4:8])[0]
    else:
        crc = struct.unpack(">I", data[:4])[0]
        ordinal, parent, plen = struct.unpack(">BBH", data[4:8])
    if plen != len(p): return None
    key = (parent ^ ((ordinal*29) & 255)) & 255
    uw = bytes(b ^ key for b in p)
    if len(uw)%2: return None
    out=bytearray()
    for i in range(0, len(uw), 2):
        if rev=="A":
            count, value = uw[i], uw[i+1]
        else:
            value, count = uw[i], uw[i+1]
        if count==0: return None
        out += bytes([value])*count
    # xor-delta
    plain=bytearray(len(out)); prev=0
    for i,b in enumerate(out):
        plain[i]=b^prev; prev=plain[i]
    plain=bytes(plain)
    if (zlib.crc32(plain)&0xffffffff) != crc: return None
    return dict(rev=rev, parent=parent, ordinal=ordinal, crc=crc, plain=plain)

cands=[]
for name, data in frags:
    for rev in ("A","B"):
        r=try_rev(data, rev)
        if r:
            r["name"]=name
            cands.append(r)
print("valid candidates:", len(cands))
# show distribution
from collections import Counter
print("by ordinal:", Counter(r["ordinal"] for r in cands))
print("by(rev,ordinal):", Counter((r["rev"],r["ordinal"]) for r in cands).most_common(10))
# chain search
by_parent={}
for r in cands:
    by_parent.setdefault(r["parent"], []).append(r)
solutions=[]
def dfs(chain, expect_ordinal):
    if len(chain)==card["blocks"]:
        if chain[-1]["crc"]==card["terminal_crc32"]:
            full=b"".join(x["plain"] for x in chain)
            if hashlib.sha256(full).hexdigest()==card["archive_sha256"]:
                solutions.append(chain[:])
        return
    prev_crc = chain[-1]["crc"] if chain else None
    tag = (prev_crc & 255) if chain else 0
    for r in by_parent.get(tag, []):
        if r["ordinal"] != expect_ordinal: continue
        if any(x is r for x in chain): continue
        chain.append(r)
        dfs(chain, (expect_ordinal+1)%8)
        chain.pop()
dfs([], 0)
print("solutions:", len(solutions))
for s in solutions[:1]:
    full=b"".join(x["plain"] for x in s)
    print("total len:", len(full))
    print("len per block:", [len(x["plain"]) for x in s])
    print("text head:", full[:200])
    # dump
    open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_folio6_c1.txt","wb").write(full)
