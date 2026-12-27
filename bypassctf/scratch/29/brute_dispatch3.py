import pickle, hashlib, struct, zlib, itertools

asts = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/jackson_asts.pkl','rb'))
ct1 = dict(asts)[1]
def trydec(prev, seq=1, dom=b"BT"):
    st = hashlib.shake_256(dom + struct.pack(">I", seq) + prev).digest(len(ct1))
    pt = bytes(a ^ b for a, b in zip(ct1, st))
    try: return zlib.decompress(pt)
    except Exception: return None

base=list("BAB20261F?450D1F0085B4FD9ED84EE549AB4F0EDC?3AD2F")
H32="0123456789ABCDEF"
templates = [
 "DISPATCH-{H}", "DISPATCH {H}", "DISPATCH:{H}", "DISPATCH_{H}", "DISPATCH{H}",
 "dispatch-{h}", "DISPATCH-{h}", "dispatch_{h}", "dispatch {h}",
 "{H}", "{h}", "0x{H}", "DISPATCH-0x{H}",
 "DISPATCH-B32-{H}", "DISPATCH-B32 {H}", "DISPATCH B32 {H}", "B32-{H}", "B32 {H}", "B32:{H}",
 "DISPATCH-{H}\n", "DISPATCH-{h}\n",
]
cnt=0
for c1 in H32:
    for c2 in H32:
        h=base.copy(); h[9]=c1; h[42]=c2
        hs=''.join(h)
        for t in templates:
            s=t.format(H=hs, h=hs.lower()).encode()
            cnt+=1
            r=trydec(s)
            if r is not None:
                print("HIT", s, r[:150]); raise SystemExit
print("tried", cnt, "no hit")
