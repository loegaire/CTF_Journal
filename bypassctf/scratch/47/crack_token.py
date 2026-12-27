import json, hashlib, hmac, struct, base64, zlib, itertools, sys

d = json.load(open(sys.argv[1]))
M = [[97, 131, 32, 256, 22, 196], [122, 197, 201, 254, 231, 184], [20, 11, 114, 253, 60, 250], [134, 251, 138, 8, 246, 208]]
coefs = [56577, 2498, 16265, 103, 62389, 62203, 61280]
bad = [4, 6, 8, 12, 13]
crt = 12888184656
subset = [0, 1, 2, 3, 10, 11]
salt_hex = d['notebook']['salt']
p1 = d['notebook']['pages'][0]

def stream(key, n, length):
    out = b''
    counter = 0
    while len(out) < length:
        out += hmac.new(key, struct.pack('>H', n) + struct.pack('>I', counter), hashlib.sha256).digest()
        counter += 1
    return out[:length]

def try_decrypt_page(page, prev, salt_bytes, key_is_digest=True):
    key_src = hashlib.sha256(prev.encode() + salt_bytes).digest()
    key = key_src if key_is_digest else key_src.hex().encode()
    body = base64.b64decode(page['body'])
    ks = stream(key, page['number'], len(body))
    pt = bytes(a ^ b for a, b in zip(body, ks))
    try:
        raw = zlib.decompress(pt)
    except Exception:
        return None
    if hashlib.sha256(raw).hexdigest() == page.get('sha256'):
        return raw
    return None

# build candidate 4-answer arrays
cal1_forms = [
    [coefs, bad],
    [coefs + [bad]],
    coefs + bad,
    [coefs, bad, None],
]
cal3_forms = [subset, [subset], [[0,1,2,3,10,11]]]
cands = []
for c1 in cal1_forms[:3]:
    for c3 in cal3_forms[:1]:
        arr = [M, c1, crt, c3]
        s = json.dumps(arr, separators=(',',':'))
        cands.append(("compact", s))

salt_variants = {
    "hexbytes": bytes.fromhex(salt_hex),
    "ascii": salt_hex.encode(),
}

good = []
for name, s in cands:
    tok = hashlib.sha256(s.encode()).hexdigest()
    for svn, sv in salt_variants.items():
        for kd in (True, False):
            pt = try_decrypt_page(p1, tok, sv, kd)
            if pt is not None:
                good.append((name, s[:120], svn, kd, tok, pt[:200]))
                print("SUCCESS", name, svn, kd, "tok", tok)
                print("plaintext:", pt[:400])
print("total good:", len(good))
