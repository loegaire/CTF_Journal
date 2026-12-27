import json, base64, hashlib, zlib, struct, sys
d=json.load(open('artifacts/extracted/43_Cordyceps_Transmission_solved.bin'))
cfg=d['configuration']; arc=d['archive']; dom=cfg['domain'].encode()
def decrypt_entry(seq, prev):
    ct=base64.b64decode(arc[seq-1])
    ks=hashlib.shake_256(dom+struct.pack('>I',seq)+prev).digest(len(ct))
    pt=bytes(a^b for a,b in zip(ct,ks))
    return zlib.decompress(pt)
if __name__=='__main__':
    prev=sys.argv[1].encode(); seq=int(sys.argv[2])
    open(sys.argv[3],'wb').write(decrypt_entry(seq,prev))
