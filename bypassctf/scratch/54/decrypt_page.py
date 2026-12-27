import json, hashlib, hmac, base64, zlib, struct, os, sys
J=json.load(open('scratch/54/phot4.json'))
salt=bytes.fromhex(J['notebook']['salt'])
def decrypt(n, prev):
    p=J['notebook']['pages'][n-1]
    assert int(p['number'])==n
    body=base64.b64decode(p['body'])
    key=hashlib.sha256(prev.encode()+salt).digest()
    ks=bytearray(); c=0
    while len(ks)<len(body):
        ks+=hmac.new(key,struct.pack('>H',n)+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
    pt=zlib.decompress(bytes(b^ks[i] for i,b in enumerate(body)))
    ok=hashlib.sha256(pt).hexdigest()==p['sha256']
    return pt, ok
if __name__=='__main__':
    n=int(sys.argv[1]); prev=sys.argv[2]
    pt, ok=decrypt(n, prev)
    print("note",n,"ok",ok,"len",len(pt))
    d=f'scratch/54/page{n}'; os.makedirs(d,exist_ok=True)
    open(f'{d}/note.json','wb').write(pt)
    try:
        o=json.loads(pt)
    except Exception as e:
        print("not json:", e); print(pt[:2000]); sys.exit()
    print("keys",list(o.keys()))
    print("NOTE", o.get('note'))
    print("DESCRIPTION:\n", o.get('description'))
    for k,v in o.items():
        if k not in ('note','description','evidence'):
            print("EXTRA",k,":",str(v)[:1000])
    for e in o.get('evidence',[]):
        keys=list(e.keys())
        info={k:(len(v) if isinstance(v,str) else (v if not isinstance(v,(dict,list)) else f'{type(v).__name__}[{len(v)}]')) for k,v in e.items() if k!='name'}
        print("EV", e.get('name'), keys, info)
        if 'base64' in e:
            dst=os.path.join(d,e['name']); os.makedirs(os.path.dirname(dst),exist_ok=True)
            data=base64.b64decode(e['base64']); open(dst,'wb').write(data)
        if 'json' in e:
            dst=os.path.join(d,e['name']); os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,'w').write(json.dumps(e['json'],indent=1))
        if 'text' in e:
            dst=os.path.join(d,e['name']); os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,'w').write(e['text'])
