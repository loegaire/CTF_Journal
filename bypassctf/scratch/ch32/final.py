import json, hashlib, hmac, struct, zlib, base64
d=json.load(open('artifacts/files/32_Salt_Lake_Cipher.json'))
arc=d['sealed_archive']; desc=arc['descriptor']
token=open('scratch/ch32/result44.txt').read()  # page45 content was token, result44 used as key
# Actually page45 printed token; token is the plaintext of page45, not result44.
# Recompute page45 plaintext:
prev=open('scratch/ch32/result44.txt').read()
pg=next(e for e in d['sealed_experiments'] if e['number']==45)
key=hashlib.sha256(prev.encode()).digest()
ks=b''; c=0
ct=bytes.fromhex(pg['ciphertext'])
while len(ks)<len(ct):
    ks+=hmac.new(key,bytes.fromhex(pg['nonce'])+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
token=bytes(a^b for a,b in zip(ct,ks)).decode().strip()
print('token',repr(token))
key=hashlib.sha256(token.encode()).digest()
nonce=bytes.fromhex(desc['nonce']); ct=base64.b64decode(arc['data'])
ks=b''; c=0
while len(ks)<len(ct):
    ks+=hmac.new(key,nonce+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
pt=bytes(a^b for a,b in zip(ct,ks))
dec=zlib.decompress(pt)
print('bytes',len(dec),'expected',desc['bytes'])
print('sha',hashlib.sha256(dec).hexdigest(),'expected',desc['sha256'])
open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json','wb').write(dec)
print(dec[:2000])
