import json, hashlib
from collections import Counter

def solve_note10(obj):
    ev = obj['evidence'][0]['json']
    probes = ev['probes']; target = ev['target']
    p = 251
    # probes: list of [m, c]
    best = []
    for a in range(p):
        for P in range(5, 11):
            groups = [Counter() for _ in range(P)]
            total = 0
            for m, c in probes:
                assert len(m) == len(c)
                for i in range(1, len(c)):
                    d = (c[i] - m[i] - a * c[i-1]) % p
                    groups[i % P][d] += 1
                    total += 1
            score = sum(g.most_common(1)[0][1] for g in groups)
            outliers = total - score
            best.append((outliers, a, P, scores := [g.most_common(1)[0][1] for g in groups]))
    best.sort(key=lambda x: (x[0], x[2], x[1]))
    print('top 10 by outliers:')
    for b in best[:10]:
        print(b[0], 'a=', b[1], 'P=', b[2], 'class_counts', b[3])
    return best[0], best, probes, target, p

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page10.json'))
    solve_note10(obj)

def solve_note10_full(obj):
    ev = obj['evidence'][0]['json']
    probes = ev['probes']; target = ev['target']; p = 251
    (outliers, a, P, _), best, _, _, _ = solve_note10(obj)
    # recover k by majority per class
    groups = [Counter() for _ in range(P)]
    for pi, (m, c) in enumerate(probes):
        for i in range(1, len(c)):
            d = (c[i] - m[i] - a * c[i-1]) % p
            groups[i % P][d] += 1
    k = [g.most_common(1)[0][0] for g in groups]
    # find outliers positions/cells
    out_locs = []
    for pi, (m, c) in enumerate(probes):
        for i in range(1, len(c)):
            d = (c[i] - m[i] - a * c[i-1]) % p
            if d != k[i % P]:
                out_locs.append((pi, i))
    # IV from position 0
    ivs = Counter()
    for m, c in probes:
        # c0 = m0 + k0 + a*IV
        rhs = (c[0] - m[0] - k[0]) % p
        ivs[rhs] += 1
    aIV, cnt = ivs.most_common(1)[0]
    IV = aIV * pow(a, p - 2, p) % p
    # decrypt target
    ms = []
    prev = IV
    for i, ci in enumerate(target):
        mi = (ci - k[i % P] - a * prev) % p
        ms.append(mi); prev = ci
    # try mapping to ascii
    msg_bytes = bytes(ms)
    answer = msg_bytes.decode('latin1')
    variants = {
        'bytes': msg_bytes,
        'str_ascii': answer.encode('ascii', 'ignore'),
        'strip0': msg_bytes.rstrip(b'\x00'),
    }
    matched = [name for name, v in variants.items() if hashlib.sha256(v).hexdigest() == ev['answer_sha256']]
    return {'a': a, 'P': P, 'k': k, 'IV': IV, 'outliers': out_locs,
            'iv_consistency': ivs.most_common(3),
            'plaintext_vals': ms, 'message': answer, 'sha_match': matched,
            'expected_sha': ev['answer_sha256']}
