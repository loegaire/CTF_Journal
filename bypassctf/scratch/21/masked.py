import json, itertools, collections, hashlib
o=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq16_observations.json'))
probes=o['probes']; target=o['target']; tsha=o['answer_sha256']
print("nprobes",len(probes),"ntarget",len(target),"sha",tsha)
# check orig parity property
allok=all((p[0][0]^p[0][1]^p[0][2]^p[0][3]^p[0][4]^p[0][5])==p[0][6] for p in probes)
print("orig parity ok all:",allok, "bad:",[i for i,p in enumerate(probes) if (p[0][0]^p[0][1]^p[0][2]^p[0][3]^p[0][4]^p[0][5])!=p[0][6]])
best=None
for perm in itertools.permutations(range(7)):
    masks=[]
    for j in range(7):
        cnt=collections.Counter(p[1][j]^p[0][perm[j]] for p in probes)
        masks.append(cnt.most_common(1)[0][0])
    ok=sum(1 for p in probes if all(p[1][j]==(p[0][perm[j]]^masks[j]) for j in range(7)))
    if best is None or ok>best[0]:
        best=(ok,perm,masks)
        print("new best",ok,perm,masks)
print("BEST",best)
ok,perm,masks=best
# identify bad probes
bad=[i for i,p in enumerate(probes) if not all(p[1][j]==(p[0][perm[j]]^masks[j]) for j in range(7))]
print("bad probes",bad,"count",len(bad))
# invert targets: exported[j] = orig[perm[j]] ^ masks[j] -> orig[perm[j]] = exported[j]^masks[j]
out=[]
for row in target:
    orig=[None]*7
    for j in range(7):
        if row[j] is None: continue
        orig[perm[j]]=row[j]^masks[j]
    # recover erased export value using parity of orig data bytes
    # orig[6] = XOR first 6
    # check which index missing
    missing=[i for i in range(7) if orig[i] is None]
    print("row",row,"-> orig partial",orig,"missing",missing)
    out.append(orig)

# recover missing byte using parity and build data bytes
data=bytearray()
for orig in out:
    miss=orig.index(None)
    if miss==6:
        orig[6]=0
        for i in range(6): orig[6]^=orig[i]
    else:
        # xor of all except miss (including parity 6) equals orig[miss]
        val=0
        for i in range(7):
            if i!=miss: val^=orig[i]
        orig[miss]=val
    assert orig[6]==(orig[0]^orig[1]^orig[2]^orig[3]^orig[4]^orig[5])
    print("full row",orig, "data",bytes(orig[:6]))
    data+=bytes(orig[:6])
print("DATA bytes:",data)
print("ASCII:",data.decode('latin1'))
print("sha",hashlib.sha256(data).hexdigest(),"target",tsha,"match",hashlib.sha256(data).hexdigest()==tsha)
ans=data.decode('latin1')
open('/home/thinh/ctf/bypassctf/scratch/21/seq16_masked_answer.txt','w').write(ans)
