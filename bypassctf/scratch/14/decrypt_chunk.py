import struct, hashlib, zlib, sys

PNG='/home/thinh/ctf/bypassctf/scratch/14/Aster_Meridian.png'
def load_astr():
    data=open(PNG,'rb').read()
    p=8; astr={}
    while p < len(data):
        ln=struct.unpack('>I', data[p:p+4])[0]; typ=data[p+4:p+8].decode('latin1'); payload=data[p+8:p+8+ln]
        if typ=='aSTr':
            seq=struct.unpack('>I',payload[:4])[0]; astr[seq]=payload[4:]
        p+=12+ln
    return astr

def dec(seq, prev, astr=None):
    if astr is None: astr=load_astr()
    ct=astr[seq]
    ks=hashlib.shake_256(b'AM'+struct.pack('>I',seq)+prev.encode('utf-8')).digest(len(ct))
    pt=bytes(a^b for a,b in zip(ct,ks))
    try: return zlib.decompress(pt)
    except Exception: return None

if __name__=='__main__':
    # usage: decrypt_chunk.py seq ans1 [ans2 ...]  (joined by LF), tries given order and reversed orders
    seq=int(sys.argv[1]); ans=list(sys.argv[2:])
    astr=load_astr()
    import itertools
    for perm in itertools.permutations(ans):
        prev='\n'.join(perm)
        r=dec(seq,prev,astr)
        if r is not None:
            out=f'/home/thinh/ctf/bypassctf/scratch/14/chunk_{seq:03d}.html'
            open(out,'wb').write(r)
            print("OK order", [ans.index(x) for x in perm], "len",len(r), "->",out)
            print(r[:400])
            break
    else:
        print("FAILED all orders")
