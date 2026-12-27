import json, collections, itertools
af=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_assembler-fixtures.json'))
ct=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_compound-traces.json'))
fx=af['fixtures']; fields=af['fields']; faults=af['faults']
print("fields",fields,"nfx",len(fx),"faults",faults)
print("logical opcode values:",sorted(set(f['logical'][0] for f in fx)))
print("a range",min(f['logical'][1] for f in fx),max(f['logical'][1] for f in fx))
print("b range",min(f['logical'][2] for f in fx),max(f['logical'][2] for f in fx))
# packing: serialized byte i = logical[perm[i]] ^ mask[i]
best=None
for perm in itertools.permutations(range(3)):
    # for each output position i, majority mask
    masks=[]; scores=[]
    for i in range(3):
        cnt=collections.Counter((f['logical'][perm[i]] ^ f['packed_bytes'][i]) for f in [dict(logical=x['logical'],packed_bytes=bytes.fromhex(x['packed'])) for x in fx])
        m,c=cnt.most_common(1)[0]
        masks.append(m); scores.append(c)
    # count fixtures fully consistent
    ok=0
    for f in fx:
        pb=bytes.fromhex(f['packed'])
        if all(pb[i]==(f['logical'][perm[i]]^masks[i]) for i in range(3)): ok+=1
    print("perm",perm,"masks",masks,"per-pos majorities",scores,"fixtures ok",ok)
    if best is None or ok>best[0]: best=(ok,perm,masks)
print("BEST",best)
# print details of inconsistent fixtures for best
ok,perm,masks=best
for fi,f in enumerate(fx):
    pb=bytes.fromhex(f['packed']); lg=f['logical']
    exp=[lg[perm[i]]^masks[i] for i in range(3)]
    if list(pb)!=exp:
        print("bad fixture",fi,f,"expected bytes",bytes(exp).hex(),"got",f['packed'])
