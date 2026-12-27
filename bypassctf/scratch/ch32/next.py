import json,hashlib,hmac,struct,sys
d=json.load(open('artifacts/files/32_Salt_Lake_Cipher.json'))
def decrypt(page, prev_result_json):
    key=hashlib.sha256(prev_result_json.encode()).digest()
    nonce=bytes.fromhex(page['nonce']); ct=bytes.fromhex(page['ciphertext'])
    ks=b''; c=0
    while len(ks)<len(ct):
        ks+=hmac.new(key,nonce+struct.pack('>I',c),hashlib.sha256).digest(); c+=1
    pt=bytes(a^b for a,b in zip(ct,ks))
    assert hashlib.sha256(pt).hexdigest()==page['digest'], 'digest fail'
    return pt
prev=open(sys.argv[1]).read()
num=int(sys.argv[2])
pg=next(e for e in d['sealed_experiments'] if e['number']==num)
pt=decrypt(pg,prev)
print(pt.decode())
open(f'scratch/ch32/page{num:02d}.json','wb').write(pt)
