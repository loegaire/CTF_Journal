import sqlite3,json,hashlib,hmac,zlib,base64,struct,itertools
con=sqlite3.connect('artifacts/files/46_Quarantine_Ward_Six.sqlite')
body=con.execute("select body from sealed_notes").fetchone()[0]
notes=json.loads(body)
print("notes keys",notes.keys(),"pages",len(notes['pages']))
salt_hex=notes['salt']; salt_bytes=bytes.fromhex(salt_hex)
tokens={
 "pairs_compact":"7e4d6f02c3485cf0468c2ec8657f4e9efd3502c51119222f13454ab3791d1fbf",
 "pairs_spaces":"2a9a36cb6bc71e167a56b27322fe1182847c15945a0be86fdcb87b7a92e3d124",
 "dict_compact":"c1f07014f47be58985a53ecc1ba2efb0fba4b20c174b5f109ea8ef78045b8373",
 "objs_compact":"d6a3823b90210a02cf00c241ebc0ba739c7e633745448d0c2d9bc0a89ecd06fd",
}
def try_decrypt(prev, page, salt_variants):
    n=page['number']; ct=base64.b64decode(page['body']); target=page['sha256']
    results=[]
    for sname, salt in salt_variants:
        key=hashlib.sha256(prev.encode('utf-8')+salt).digest()
        ks=b''
        counter=0
        while len(ks)<len(ct):
            ks+=hmac.new(key, struct.pack('>H',n)+struct.pack('>I',counter), hashlib.sha256).digest()
            counter+=1
        pt=bytes(a^b for a,b in zip(ct,ks))
        try:
            dec=zlib.decompress(pt)
        except Exception:
            try:
                dec=zlib.decompress(pt, -15)
            except Exception:
                continue
        if hashlib.sha256(dec).hexdigest()==target:
            results.append((sname,dec))
        else:
            results.append((sname+"(hashmismatch)",dec))
    return results

salt_variants=[("salt_bytes",salt_bytes),("salt_hex_utf8",salt_hex.encode()),("salt_with_nul",salt_bytes+b'\x00')]
for name,tok in tokens.items():
    res=try_decrypt(tok, notes['pages'][0], salt_variants)
    print("token",name,"->",[(s,d[:80]) for s,d in res[:3]])
