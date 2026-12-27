import sqlite3,json,hashlib,hmac,zlib,base64,struct
con=sqlite3.connect('artifacts/files/46_Quarantine_Ward_Six.sqlite')
notes=json.loads(con.execute("select body from sealed_notes").fetchone()[0])
tok=open('dumps/46_chain.json').read()
# recompute token
d=json.load(open('dumps/46_chain.json'))
pairs=[[k, d['final'][k]] for k in sorted(d['final'])]
tok=hashlib.sha256(json.dumps(pairs,separators=(',',':')).encode()).hexdigest()
salt=bytes.fromhex(notes['salt'])
def decrypt(prev,page):
    n=page['number']; ct=base64.b64decode(page['body'])
    key=hashlib.sha256(prev.encode()+salt).digest()
    ks=b''; c=0
    while len(ks)<len(ct):
        ks+=hmac.new(key,struct.pack('>H',n)+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
    pt=bytes(a^b for a,b in zip(ct,ks))
    dec=zlib.decompress(pt)
    assert hashlib.sha256(dec).hexdigest()==page['sha256'], n
    return dec
prev=tok
out=[]
for p in notes['pages']:
    dec=decrypt(prev,p)
    out.append(dec.decode())
    prev=hashlib.sha256(dec).hexdigest()  # guess next uses sha256(dec) hex
print('\n\n'.join(f"--- page {i+1} ---\n{x}" for i,x in enumerate(out)))
open('dumps/46_pages.txt','w').write('\n\n'.join(f"--- page {i+1} ---\n{x}" for i,x in enumerate(out)))
