import json, hashlib, hmac, struct, base64, zlib, sys
d = json.load(open(sys.argv[1]))
salt_hex = d['notebook']['salt']
tok = "f7ddea4dabbab952353ab272d44057c3f9c67275041c56f4ec23fd01524f3cc2"
def dec(page, prev, salt_bytes):
    key = hashlib.sha256(prev.encode() + salt_bytes).digest()
    body = base64.b64decode(page['body']); out=b''; c=0
    while len(out) < len(body):
        out += hmac.new(key, struct.pack('>H', page['number'])+struct.pack('>I', c), hashlib.sha256).digest(); c+=1
    pt = bytes(a^b for a,b in zip(body,out))
    raw = zlib.decompress(pt)
    assert hashlib.sha256(raw).hexdigest()==page['sha256']
    return raw
raw = dec(d['notebook']['pages'][0], tok, bytes.fromhex(salt_hex))
print(json.dumps(json.loads(raw), indent=1)[:4000])
