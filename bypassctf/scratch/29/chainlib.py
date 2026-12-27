import pickle, hashlib, struct, zlib, re, json, html

ASTS = dict(pickle.load(open('/home/thinh/ctf/bypassctf/scratch/jackson_asts.pkl','rb')))

def unseal(seq, prev_bytes, dom=b"BT"):
    ct = ASTS[seq]
    ks = hashlib.shake_256(dom + struct.pack(">I", seq) + prev_bytes).digest(len(ct))
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    return zlib.decompress(pt)

def parse_record(seq, plain):
    s = plain.decode('utf-8')
    title = re.search(r'<title>(.*?)</title>', s)
    arts = re.findall(r'<article>(.*?)</article>', s, re.S)
    out = []
    for a in arts:
        h2 = re.search(r'<h2>(.*?)</h2>', a, re.S)
        name = html.unescape(h2.group(1)).strip() if h2 else '?'
        pre = re.search(r'<pre>(.*?)</pre>', a, re.S)
        text = html.unescape(pre.group(1)) if pre else ''
        js = re.search(r'<script type="application/json">(.*?)</script>', a, re.S)
        obs = json.loads(js.group(1)) if js else None
        out.append(dict(name=name, text=text, obs=obs))
    return title.group(1) if title else '?', out

if __name__ == '__main__':
    prev = b'DISPATCH-BAB24261FF450D5F0081B4FD9ED84EE549AB4F0EDC23AD2F'
    for seq in (1,):
        plain = unseal(seq, prev)
        title, arts = parse_record(seq, plain)
        print(title, [a['name'] for a in arts])
        for a in arts:
            print('---', a['name'])
            print(a['text'][:400])
            print('obs keys:', list(a['obs'][0]['json'].keys()) if a['obs'] else None)
