#!/usr/bin/env python3
"""43 folio6 cryptogram0: Textile Codec."""
import json, base64, zlib, hashlib
from collections import Counter

f=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_rec6.bin"))
c0=f["cryptograms"][0]
obs=c0["observations"]
cal=[o for o in obs if o["name"]=="codec-calibration.json"][0]["json"]
card=[o for o in obs if o["name"]=="archive-card.json"][0]["json"]
# initial MTF table
table=[]
for wi in cal["witnesses"]:
    v=Counter(wi["observations"]).most_common(1)[0][0]
    table.append((wi["index"], v))
table=[v for i,v in sorted(table)]
assert len(table)==95

def mtf_decode(indices, init):
    lst=init[:]
    out=bytearray()
    for idx in indices:
        if idx>=len(lst): return None
        c=lst.pop(idx); lst.insert(0,c); out.append(c)
    return bytes(out)

def ibwt_last_column(L):
    # return all rotations sorted table's rows? We'll return function to get row k
    n=len(L)
    # standard inverse BWT producing each row:
    # build F = sorted(L), next array
    from collections import defaultdict
    F=sorted(L)
    # compute LF mapping
    counts=defaultdict(list)
    for i,c in enumerate(L): counts[c].append(i)
    pos={}
    occ={}
    LF=[0]*n
    for i,c in enumerate(L):
        occ[c]=occ.get(c,0)+1
        LF[i]= (sum(1 for ch in F if ch<c) if False else 0) # slow; do properly
    # proper LF: sorted positions
    sorted_idx=sorted(range(n), key=lambda i:(L[i], i))
    LF=[0]*n
    for rank,i in enumerate(sorted_idx):
        LF[i]=rank
    # row k: start row r=k; walk backwards n times: row's last column char = L[r], then r=LF[r]
    def row(k):
        r=k
        chars=[]
        for _ in range(n):
            chars.append(L[r])
            r=LF[r]
        return bytes(reversed(chars))
    return row

def decode_weave(data):
    crc=int.from_bytes(data[0:4],"big")
    usize=int.from_bytes(data[4:6],"big")
    parent=data[6]
    stream=data[7:]
    if len(stream)%2: return None
    idxs=[]
    for i in range(0,len(stream),2):
        cnt, val = stream[i], stream[i+1]
        if cnt==0: return None
        idxs.extend([val]*cnt)
    bwt=mtf_decode(idxs, table)
    if bwt is None or len(bwt)!=usize: return (None, dict(crc=crc, usize=usize, parent=parent, err=f"len {len(bwt) if bwt else None} vs {usize}"))
    rowf=ibwt_last_column(bwt)
    results=[]
    for k in range(usize):
        p=rowf(k)
        if (zlib.crc32(p)&0xffffffff)==crc:
            results.append(p)
    return (results, dict(crc=crc, usize=usize, parent=parent))

weaves=[(o["name"], base64.b64decode(o["base64"])) for o in obs if o["name"].startswith("weaves/")]
valid=[]
for name,data in weaves:
    res, meta = decode_weave(data)
    if res:
        for p in res:
            txt=p.decode('latin1')
            valid.append(dict(name=name, crc=meta["crc"], parent=meta["parent"], plain=p, txt=txt))
        print(name, meta, "crc-match-rows:", len(res), "plain:", [r.decode('latin1')[:30] for r in res])
    else:
        print(name, meta, "NO VALID ROW")
print("total valid:", len(valid))
# Save all valid weaves
json.dump([{k:(v.decode('latin1') if k=='plain' else v) for k,v in r.items()} for r in valid],
          open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/43_folio6_c0_valid.json","w"), indent=1)
