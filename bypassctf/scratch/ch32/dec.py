import json, hashlib, hmac, struct, zlib, sys

def stream_xor(key, nonce, ct):
    ks=b''; c=0
    while len(ks)<len(ct):
        ks+=hmac.new(key, bytes.fromhex(nonce)+struct.pack('>I',c), hashlib.sha256).digest(); c+=1
    return bytes(a^b for a,b in zip(ct,ks))

d=json.load(open('artifacts/files/32_Salt_Lake_Cipher.json'))
prev=open('scratch/ch32/result01.txt').read()  # canonical JSON string of result
key=hashlib.sha256(prev.encode()).digest()
pg=d['sealed_experiments'][0]
ct=bytes.fromhex(pg['ciphertext'])
pt=stream_xor(key,pg['nonce'],ct)
print('digest match',hashlib.sha256(pt).hexdigest()==pg['digest'])
print('len',len(pt))
print(pt[:2000])
open('scratch/ch32/page02.json','wb').write(pt)
