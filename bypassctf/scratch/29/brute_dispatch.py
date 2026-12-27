import pickle, hashlib, struct, zlib, itertools, string

asts = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/jackson_asts.pkl','rb'))
ct1 = dict(asts)[1]
print("ct1 len", len(ct1), "seqs", [s for s,_ in asts])

def trydec(prev, seq=1, dom=b"BT"):
    st = hashlib.shake_256(dom + struct.pack(">I", seq) + prev).digest(len(ct1))
    pt = bytes(a ^ b for a, b in zip(ct1, st))
    try:
        return zlib.decompress(pt)
    except Exception:
        return None

hbase = list("BAB20261F?450D1F0085B4FD9ED84EE549AB4F0EDC?3AD2F")
HexU = "0123456789ABCDEF"
hits=[]
count=0
for c1 in HexU:
    for c2 in HexU:
        h = hbase.copy(); h[9]=c1; h[42]=c2
        H = ''.join(h)
        for variant in [
            "DISPATCH-"+H, "DISPATCH-"+H.lower(), "dispatch-"+H.lower(), "DISPATCH-"+H.lower(),
            H, H.lower(), "DISPATCH "+H, "DISPATCH:"+H, "DISPATCH_"+H,
            "DISPATCH-"+H+"\n", H+"\n",
        ]:
            b=variant.encode()
            r=trydec(b)
            count+=1
            if r is not None:
                hits.append((variant, r[:120]))
                print("HIT:", repr(variant), r[:120])
print("tried", count, "hits", len(hits))
