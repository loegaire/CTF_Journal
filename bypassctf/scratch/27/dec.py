import sys, json, base64, hashlib, zlib, struct

ART = '/home/thinh/ctf/bypassctf/artifacts/27/Winter_Protocol.txt'
WORK = '/home/thinh/ctf/bypassctf/scratch/27/'
DISPATCH = 'DISPATCH-F9079D285EC075D731C6DBD159CC7C484DFD95E70E09F47C'


def load_archive():
    with open(ART, 'r', encoding='utf-8') as f:
        header = json.loads(f.readline())
        lines = [f.readline().rstrip('\n') for _ in range(55)]
    return header, lines


def decode_record(n, prev, lines=None, header=None):
    if lines is None:
        header, lines = load_archive()
    seq_s, b85 = lines[n-1].split('|', 1)
    assert int(seq_s) == n, (seq_s, n)
    ct = base64.b85decode(b85)
    key = hashlib.shake_256(b'WP' + struct.pack('>I', n) + prev.encode('utf-8')).digest(len(ct))
    pt = bytes(a ^ b for a, b in zip(ct, key))
    z = zlib.decompress(pt)
    return z, json.loads(z)


def summarize(rec, z=None):
    print("batch", rec.get('batch'), "cases", len(rec['cases']), ("len %d" % len(z)) if z else "")
    for i, c in enumerate(rec['cases']):
        print("=" * 90)
        print("CASE", i, ":", c.get('record'))
        print("SPEC:", c['specification'])
        obs = c.get('observations', [])
        print("obs", len(obs))
        for o in obs:
            if 'json' in o:
                s = json.dumps(o['json'])
                print("  JSON", o['name'], "len", len(s), "->", s[:600])
            elif 'base64' in o:
                print("  B64", o['name'], "b64len", len(o['base64']))
        for k in c:
            if k not in ('record', 'specification', 'observations'):
                print("  EXTRA", k, str(c[k])[:200])


if __name__ == '__main__':
    n = int(sys.argv[1])
    answers = json.load(open(WORK + 'answers.json'))
    if n == 1:
        prev = DISPATCH
    else:
        prev = "\n".join(answers[str(n-1)])
    z, rec = decode_record(n, prev)
    open(WORK + 'rec%d.json' % n, 'wb').write(z)
    print("DECODED record", n)
    summarize(rec, z)
