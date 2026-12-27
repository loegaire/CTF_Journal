#!/usr/bin/env python3
"""Decrypt and show folio N (1-based) of 43 chain using saved answers; writes 43_recN.bin."""
import json, base64, hashlib, zlib, struct, sys
BASE="/home/thinh/ctf/bypassctf/scratch/agents/omp1/"
d=json.load(open(BASE+"43_payload.bin"))
answers=json.load(open(BASE+"43_answers.json"))
dispatch=open(BASE+"43_dispatch.bin","rb").read().decode()
def dec(idx, prev):
    ct=base64.b64decode(d["archive"][idx])
    stream=hashlib.shake_256(b"SC"+struct.pack(">I",idx+1)+prev.encode()).digest(len(ct))
    return zlib.decompress(bytes(x^y for x,y in zip(ct,stream)))
def prev_for(idx):
    if idx==0: return dispatch
    return "\n".join(answers[str(idx)])
N=int(sys.argv[1])
idx=N-1
prev=prev_for(idx)
out=dec(idx, prev)
open(BASE+f"43_rec{N}.bin","wb").write(out)
try:
    f=json.loads(out)
except Exception:
    print("NON-JSON plaintext:", out[:1000])
    sys.exit(0)
print("folio:", f.get("folio"), "cryptograms:", len(f["cryptograms"]))
for i,c in enumerate(f["cryptograms"]):
    print("="*30, i, c["record"])
    print(c["specification"][:900])
    for o in c["observations"]:
        js=o.get("json")
        if isinstance(js,dict):
            def summ(v):
                if isinstance(v,list): return f"list[{len(v)}]"
                if isinstance(v,dict): return f"dict[{len(v)}]"
                if isinstance(v,str) and len(v)>60: return f"str[{len(v)}] {v[:30]}"
                return v
            print(" obs", o["name"], {k:summ(v) for k,v in js.items()})
        elif o.get("base64"):
            print(" obs", o["name"], "base64 len:", len(o["base64"]))
        else:
            print(" obs", o["name"], str(o)[:200])
