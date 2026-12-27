import json, hashlib, zlib, struct, sys
d=json.load(open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json'))
arc=d['archive']; entries=arc['entries']; ctrl=arc['control']
domain=ctrl['domain'].encode()
def decrypt_entry(seq, previous):
    ct=bytes.fromhex(entries[seq-1])
    ks=hashlib.shake_256(domain+struct.pack('>I',seq)+previous.encode()).digest(len(ct))
    pt=bytes(a^b for a,b in zip(ct,ks))
    return zlib.decompress(pt)
if __name__=='__main__':
    prev=sys.argv[1] if len(sys.argv)>1 else 'DISPATCH-7273EA76C863A0149C0EB719A07BD38D95FB37F7FB16FD30'
    seq=int(sys.argv[2]) if len(sys.argv)>2 else 1
    pt=decrypt_entry(seq,prev)
    print(pt.decode())
