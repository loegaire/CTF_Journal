import re,json,base64,zlib,hmac,hashlib,struct
text=open('artifacts/files/51_Emergency_Interlock.vcd').read()
for tag,body in re.findall(r'\$comment\s+(\S+)\s+(.*?)\s+\$end', text, re.S):
    if tag=='NOTES4':
        notes=json.loads(base64.b64decode(body))
salt=bytes.fromhex(notes['salt'])
token_hex='8a86e5f0e8dbc68f67321a9c75e0a7d636cbba9e551f7ba983b4bedbac2432f2e079937f7bf5bc6a5446e27e2cd2c9b243fa22a819703a5b2b3ac7739504d7552f9927711cbebc9e7acd6c032737199ee082a07f9d525275b068'
# wait token 90 bytes -> hex length 180; check
print('token len',len(token_hex))
def decrypt(prev,page):
    key=hashlib.sha256(prev.encode('utf-8') if isinstance(prev,str) else prev + salt).digest() if False else None
    msg=(prev.encode('utf-8') if isinstance(prev,str) else prev)+salt
    key=hashlib.sha256(msg).digest()
    body=base64.b64decode(page['body'])
    stream=b''
    c=0
    while len(stream)<len(body):
        stream+=hmac.new(key, struct.pack('>HI',page['number'],c), hashlib.sha256).digest()
        c+=1
    pt=bytes(a^b for a,b in zip(body,stream))
    try:
        out=zlib.decompress(pt)
    except Exception as e:
        return None, str(e), pt[:32]
    ok=hashlib.sha256(out).hexdigest()==page['sha256']
    return out, ok, None

pages={p['number']:p for p in notes['pages']}
for prevname,prev in [('hexstr',token_hex),('raw',bytes.fromhex(token_hex))]:
    out,ok,err=decrypt(prev,pages[1])
    print(prevname, ok if out is not None else err, len(out) if out else None)
    if out:
        print(out[:200])
