import pickle, hashlib, struct, zlib, json, base64

asts = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/jackson_asts.pkl','rb'))
ct1 = dict(asts)[1]
def trydec(prev, seq=1, dom=b"BT"):
    st = hashlib.shake_256(dom + struct.pack(">I", seq) + prev).digest(len(ct1))
    pt = bytes(a ^ b for a, b in zip(ct1, st))
    try: return zlib.decompress(pt)
    except Exception: return None

d=json.load(open('label_atlas_data.json'))
parts={pl:''.join(d[str(n)][pl][6] for n in range(1,17) if pl in d[str(n)]) for pl in 'ABCDEF'}
stream=''.join(parts[p] for p in 'ABCDEF')
raw=base64.b32decode(stream+'====')
h='BAB20261F?450D1F0085B4FD9ED84EE549AB4F0EDC?3AD2F'
cands={}
def add(name, b):
    if isinstance(b,str): b=b.encode()
    cands[name]=b
add('stream', stream); add('stream_lower', stream.lower())
add('stream_pad', stream+'====')
add('raw', raw)
add('DISPATCH-hex_question', 'DISPATCH-'+h)
add('hex_question', h)
add('disp_body_raw_decode', b'DISPATCH-'+raw[9:])
# variants of the two unknown bytes: maybe raw decode with 0xc6 as '?' etc
for name,bb in list(cands.items()):
    add(name+'_nl', bb+b'\n')
    add(name+'_upper', bb.upper() if isinstance(bb,bytes) else bb)
# also: maybe dispatch = "DISPATCH-B32" + something, or "B32 / A-F"
for s in ["DISPATCH B32", "DISPATCH B32 / A-F", "DISPATCH-B32", "DISPATCH-B32 / A-F", "B32", "B32 / A-F",
          "DISPATCH", "DISPATCH-", "recovered dispatch", "B32/A-F"]:
    add(s, s)
# maybe the answer is the sha256 of the decoded dispatch or similar
for name,bb in list(cands.items()):
    if len(bb)>20:
        add(name+'_sha256hex', hashlib.sha256(bb).hexdigest())
        add(name+'_sha256raw', hashlib.sha256(bb).digest())
hits=[]
for name,bb in cands.items():
    r=trydec(bb)
    if r is not None:
        hits.append((name,bb[:60],r[:100])); print("HIT", name, bb[:60], r[:100])
print("tried", len(cands), "hits", len(hits))
