import json, hashlib, copy
o=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq19_observations.json'))
initial=o['initial']; journal=o['journal']; target=o['target']; tsha=o['answer_sha256']
dir={k:bytearray(bytes.fromhex(v)) for k,v in initial.items()}
snaps={}
js=sorted(journal,key=lambda e:e[0])
errs=0
for e in js:
    seq,typ=e[0],e[1]
    if typ=='checkpoint':
        name=e[2]; snaps[name]={k:bytearray(v) for k,v in dir.items()}
    elif typ=='rollback':
        name=e[2]
        if name not in snaps: print("MISSING SNAP",seq,name); errs+=1; continue
        dir={k:bytearray(v) for k,v in snaps[name].items()}
    elif typ=='rename':
        src,dst=e[2],e[3]
        if src not in dir: print("rename missing src",seq,src,dst,"dir keys",sorted(dir)); errs+=1; continue
        dir[dst]=dir.pop(src)
    elif typ=='xor':
        name,off,dat=e[2],e[3],bytes.fromhex(e[4])
        assert len(dat)==7
        if name not in dir: print("xor missing",seq,name); errs+=1; continue
        buf=dir[name]
        for i,b in enumerate(dat):
            buf[off+i]^=b
    else: print("unknown type",typ)
print("errors",errs,"final files",len(dir))
print("target in dir?",target in dir)
if target in dir:
    hx=bytes(dir[target]).hex()
    print("target hex",hx)
    print("sha of hex",hashlib.sha256(hx.encode()).hexdigest(),"target",tsha,"match",hashlib.sha256(hx.encode()).hexdigest()==tsha)
    print("sha of raw",hashlib.sha256(bytes(dir[target])).hexdigest(),"match",hashlib.sha256(bytes(dir[target])).hexdigest()==tsha)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq19_rollback_answer.txt','w').write(hx)
