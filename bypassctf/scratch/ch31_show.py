import pickle
st = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/ch31_parsed.pkl', 'rb'))
recs = st["recs"]
def show(r):
    b = r["body"]
    print(f"rec {r['i']} tag {r['tag']} gen {r['gen']} kind {r['kind']} logical?", r["tag"])
    print("  head hex:", b[:64].hex())
    try:
        t = b.rstrip(b'\x00').decode('utf-8', 'replace')
        if all(32 <= ord(c) < 127 or c in '\n\r\t' for c in t[:200]):
            print("  text:", t[:300])
    except Exception:
        pass
for r in recs:
    if r["kind"] == 5:
        show(r)
        break
for r in recs:
    if r["kind"] == 4:
        show(r)
        break
for r in recs:
    if r["kind"] == 3:
        show(r)
        break
for r in recs:
    if r["kind"] == 1:
        show(r)
        break
for r in recs:
    if r["kind"] == 2:
        show(r)
        break
