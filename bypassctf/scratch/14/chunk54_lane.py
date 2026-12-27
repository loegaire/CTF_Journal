import re,json,base64,hashlib
from collections import Counter
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_054.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
card=obj[0]['json']
print("card keys",card.keys(),"sha",card['archive_sha256'],"size",card['size'],"width",card['width'],"faults",card['faults'],"calib",len(card['calibration']))
cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in card['calibration']]
# for each emitted slot j, vote (p,m)
slot_cands=[]
for j in range(8):
    votes=Counter()
    for O,E in cal:
        for p in range(8):
            votes[(p,O[p]^E[j])]+=1
    top=votes.most_common(5)
    print("slot",j,"top",top)
    slot_cands.append(top[0])
# choose assignment from best per slot, check distinct p
perm=[None]*8; masks=[None]*8; used=set()
# do a small search / straightforward if unique top
for j,(pm,cnt) in enumerate(slot_cands):
    p,m=pm; perm[j]=p; masks[j]=m; used.add(p)
print("perm slots",perm,"masks",masks,"distinct",len(used))
# identify good rows
good=[]; bad=[]
for ri,(O,E) in enumerate(cal):
    ok=all((O[perm[j]]^masks[j])==E[j] for j in range(8))
    (good if ok else bad).append(ri)
print("good rows",len(good),"bad rows",bad)
# lanes
lanes=[]
for i in range(8):
    e=obj[1+i]
    data=base64.b64decode(e['base64'])
    lanes.append(data)
    print("lane",i,e['name'],"len",len(data),"first bytes",data[:10])
nwords=len(lanes[0])
print("lane len",nwords,"size/8",card['size']/8)
# reconstruct original word bytes: emitted slot j -> original position perm[j]
# original word k: O[perm[j]] = lane[j][k]^mask[j]
# lane order? "lanes stored separately, in exported-slot order": lanes 0..7 correspond emitted slot 0..7
out=bytearray()
for k in range(nwords):
    w=bytearray(8)
    for j in range(8):
        w[perm[j]]=lanes[j][k]^masks[j]
    out+=w
print("reconstructed len",len(out))
trim=bytes(out[:card['size']])
print("trim len",len(trim),"sha",hashlib.sha256(trim).hexdigest(),"match",hashlib.sha256(trim).hexdigest()==card['archive_sha256'])
# try also lane order maybe exported slot i reversed? print sha candidates
if hashlib.sha256(trim).hexdigest()!=card['archive_sha256']:
    # try mapping lane i -> original position i directly without perm? etc
    pass
print("offset 256 48 bytes",repr(trim[256:256+48]))
# ---- inspect article1 structure ----
obj1=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
print("art1 entries",len(obj1))
for e in obj1:
    j=e['json']
    print("entry",e.get('name'),"keys",list(j.keys()))
    for k,v in j.items():
        if isinstance(v,list):
            print("  ",k,"len",len(v),"sample",str(v[:3])[:800])
        else:
            print("  ",k,"=",v)
