import pickle, hashlib, struct, zlib, itertools

asts = dict(pickle.load(open('/home/thinh/ctf/bypassctf/scratch/jackson_asts.pkl', 'rb')))
ct1 = asts[1]

def trydec(prev):
    st = hashlib.shake_256(b"BT" + struct.pack(">I", 1) + prev).digest(len(ct1))
    pt = bytes(a ^ b for a, b in zip(ct1, st))
    try:
        return zlib.decompress(pt)
    except Exception:
        return None

seps = [" ", "/", " - ", "-", ":", ",", "|", ""]
toks = ["DISPATCH", "dispatch", "Dispatch", "B32", "b32", "A-F", "A-F", "AF", "recovered", "RECOVERED"]
cands = set()
# dispatch line variants
for seq in itertools.permutations(["B32", "A-F"], 2):
    for sep in seps:
        cands.add(seq[0] + sep + seq[1])
        cands.add("DISPATCH" + " " + seq[0] + sep + seq[1])
        cands.add("DISPATCH" + sep + seq[0] + sep + seq[1])
        cands.add(seq[0] + sep + seq[1] + sep + "DISPATCH")
for pre in ["DISPATCH ", "DISPATCH: ", "DISPATCH/", "DISPATCH-", "dispatch "]:
    for body in ["B32", "B32/A-F", "B32 / A-F", "B32 A-F", "B32-A-F", "B32 A-F 288", "B32 288"]:
        cands.add(pre + body)
cands.update(["recovered dispatch", "Recovered dispatch", "Recovered Dispatch", "RECOVERED DISPATCH",
              "recovered_dispatch", "recovered-dispatch", "recovereddispatch", "recovered dispatch: B32",
              "recovered dispatch B32", "recovered dispatch: B32 / A-F"])
# also: field-record canonical answer maybe the JSON of some ones? try the whole field-record JSON string forms
fr = '{"atlas":[35,90,10,96],"plates":[[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]],"range2":[[0,4,921],[3,4,784],[0,3,1568],[1,3,980],[1,4,980],[1,5,3332],[2,5,8036],[2,4,2548],[1,2,5096],[0,2,5684],[3,5,5096],[0,5,1960],[2,3,1764],[4,5,1960],[0,1,196]]'
hits = []
for c in cands:
    for b in (c.encode(), c.encode().lower(), c.encode().upper()):
        r = trydec(b)
        if r:
            hits.append((c, r[:80])); break
print("tried", len(cands), "hits", hits[:3])
