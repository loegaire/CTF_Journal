import json,hashlib,hmac,struct,itertools
edges=json.load(open('scratch/61/edges.json')); E={int(k):v for k,v in edges.items()}
data=json.load(open('scratch/61/decompressed.bin'))
print('sealed_audit keys',data['sealed_audit'].keys())
for k,v in data['sealed_audit'].items():
    if k!='ciphertext_hex': print(' ',k,'=',v)
ct=bytes.fromhex(data['sealed_audit']['ciphertext_hex']); print('ciphertext bytes',len(ct))
def terms(rec):
    b,mode,rho,small,large,src,dst,tag,g,area=rec
    t1=area
    t2=(b+1)*(area+19*tag+7*g+11*src+13*dst)
    return t1,t2
# enumerate forward banks 0..11 starting node2, collect paths ending node0
fwd=[]
def fdfs(b,cur,path,s1,s2):
    if b==12:
        if cur==0: fwd.append((s1%65521,s2%65519,path))
        return
    for e in E[b]:
        rec=e['rec']
        if rec[5]==cur:
            t1,t2=terms(rec)
            fdfs(b+1,rec[6],path+(e,),s1+t1,s2+t2)
fdfs(0,2,(),0,0)
print('fwd paths end0',len(fwd))
# backward banks 23..12 ending dest1, collect paths keyed by start node at bank12
bwd={}
def bdfs(b,cur,path,s1,s2):
    if b==11:
        key=(cur,(18769-s1)%65521,(31463-s2)%65519)
        bwd.setdefault(key,[]).append((s1%65521,s2%65519,path))
        return
    for e in E[b]:
        rec=e['rec']
        if rec[6]==cur:
            t1,t2=terms(rec)
            bdfs(b-1,rec[5],path+(e,),s1+t1,s2+t2)
bdfs(23,1,(),0,0)
print('bwd paths',sum(len(v) for v in bwd.values()))
sol=[]
for s1,s2,path in fwd:
    key=(0,(18769-s1)%65521,(31463-s2)%65519)
    for bs1,bs2,bpath in bwd.get(key,[]):
        sol.append(list(path)+list(bpath))
print('routes matching contract:',len(sol))
for route in sol:
    print('ROUTE:',[(e['rec'][0],e['pair'],e['rec'][5],e['rec'][6],e['rec'][9]) for e in route])
if sol:
    route=sol[0]
    material=[e['rec'] for e in route]
    # ensure increasing bank
    assert [r[0] for r in material]==list(range(24))
    # try serialization variants
    def try_dec(material,desc):
        for seps in [(',',':')]:
            js=json.dumps(material,separators=seps).encode('ascii')
            key=hashlib.sha256(js).digest()
            # keystream
            ks=bytearray(); ctr=0
            while len(ks)<len(ct):
                ks.extend(hmac.new(key,struct.pack('>I',ctr),hashlib.sha256).digest()); ctr+=1
            pt=bytes(a^b for a,b in zip(ct,ks))
            print(desc,'js len',len(js),'pt len',len(pt),'pt repr',repr(pt[:300]))
            print(' sha256(pt)',hashlib.sha256(pt).hexdigest())
            open('scratch/61/decrypted.bin','wb').write(pt)
            try:
                print(' text',pt.decode('utf-8',errors='replace'))
            except Exception as e: print(' decode err',e)
    try_dec(material,'array')
