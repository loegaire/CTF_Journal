import hashlib, json, base64, binascii, struct
pat="BAB20261F?450D1F0085B4FD9ED84EE549AB4F0EDC?3AD2F"
def match(hx):
    h=hx.lower()
    # look for pattern with 2 wildcards as substring (case-insensitive on uppercase target)
    P=pat.lower()
    for off in range(0, max(1,len(h)-48+1)):
        sub=h[off:off+48]
        if len(sub)<48: break
        ok=all(P[i]=='?' or P[i]==sub[i] for i in range(48))
        if ok: return off
    return None

atlas=open('atlas_chars.txt').read().split('\n')[:96]
atlas_join=''.join(atlas)
d=json.load(open('label_atlas_data.json'))
parts={pl:''.join(d[str(n)][pl][6] for n in range(1,17) if pl in d[str(n)]) for pl in 'ABCDEF'}
stream=''.join(parts[p] for p in 'ABCDEF')
raw=base64.b32decode(stream+'====')
fr=open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png','rb').read()
# extract tEXt values
import re
texts=re.findall(rb'tEXt([ -~]{0,200})', fr)

cands={}
def add(n,b):
    if isinstance(b,str): b=b.encode()
    cands[n]=b
add('atlas_join',atlas_join)
add('atlas_rows_nl','\n'.join(atlas))
add('stream',stream)
add('stream_pad',stream+'====')
add('raw',raw)
add('png',fr)
add('token','84c2d823c04c88f5cbf98cb6421a44bf1d0746111117c3571cb3968be404380b')
add('title',"Jackson's Lost Patrol")
add('title2','Jacksons_Lost_Patrol.png')
add('plainpng',open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png','rb').read())
for t in texts: add('text_'+str(len(t)), t)
# field-record json canonical forms
field={"atlas":[35,90,10,96],"plates":[[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]],"range2":[[0,4,921],[3,4,784],[0,3,1568],[1,3,980],[1,4,980],[1,5,3332],[2,5,8036],[2,4,2548],[1,2,5096],[0,2,5684],[3,5,5096],[0,5,1960],[2,3,1764],[4,5,1960],[0,1,196]],"faults":1,"dispatch":"B32"}
for opt in [dict(), {'separators':(',',':')}]:
    add('field_json'+str(opt), json.dumps(field, **opt))
add('field_sorted', json.dumps(field, sort_keys=True, separators=(',',':')))

funcs = ['md5','sha1','sha224','sha256','sha384','sha512','sha3_224','sha3_256','sha3_384','sha3_512','blake2b','blake2s']
hits=0
for name,b in cands.items():
    outs={}
    for f in funcs:
        hh=getattr(hashlib,f)(b)
        outs[f+'_hex']=hh.hexdigest()
        outs[f+'_raw']=hh.digest()
    for f in ['shake_128','shake_256']:
        for n in (24,32,48,64):
            outs[f'{f}_{n}']=getattr(hashlib,f)(b).digest(n)
    for k,v in outs.items():
        hx = v.hex() if isinstance(v,bytes) else v
        m=match(hx)
        if m is not None:
            hits+=1
            print("HIT", name, k, "off", m, hx)
    # also hash of hexdigest string
print("done, hits", hits)
