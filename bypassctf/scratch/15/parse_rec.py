import struct, json
pt=open('entry01_raw.bin','rb').read()
assert pt[:4]==b'NRC4'
p=4; recs=[]
while p+4<=len(pt):
    L=struct.unpack('<I',pt[p:p+4])[0]; p+=4
    recs.append(json.loads(pt[p:p+L].decode('utf-8'))); p+=L
print("n recs", len(recs), "end", p, len(pt))
for i,r in enumerate(recs):
    print(f"\n=== record {i}: keys={list(r.keys())}")
    for k,v in r.items():
        s=json.dumps(v)
        print(f"  {k}: {s[:400]}{'...' if len(s)>400 else ''}")
