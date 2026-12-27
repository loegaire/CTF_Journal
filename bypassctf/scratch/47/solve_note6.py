import json, itertools, hashlib
from collections import Counter

def solve_note6(obj):
    cap = obj['evidence'][0]['json']
    chd = obj['evidence'][1]['json']
    bit_limit = cap['bit_limit']; nfault = cap['faults']
    channels = {c['channel']: c for c in chd['channels']}
    per_fault = chd['faults_per_channel']
    cal = {}
    cal_inliers = {}
    for cid, c in channels.items():
        p = c['modulus']
        vecs = [(x % p, y % p) for x, y in c['test_vectors']]
        cands = Counter()
        for i, j in itertools.combinations(range(len(vecs)), 2):
            x1, y1 = vecs[i]; x2, y2 = vecs[j]
            dx = (x2 - x1) % p
            if dx == 0: continue
            g = (y2 - y1) * pow(dx, p - 2, p) % p
            if g == 0: continue
            b = (y1 - g * x1) % p
            cands[(g, b)] += 1
        best = None
        for (g, b), _ in cands.items():
            inl = sum(1 for x, y in vecs if (g*x + b) % p == y)
            if best is None or inl > best[0]:
                best = (inl, g, b)
        assert best is not None
        inl, g, b = best
        assert inl == len(vecs) - per_fault, (cid, inl, len(vecs) - per_fault)
        cal[cid] = (p, g, b)
        cal_inliers[cid] = inl
    # Residues for capture records
    records = cap['records']
    residues = []
    for r in records:
        cid = r['channel']
        p, g, b = cal[cid]
        res = pow(g, p - 2, p) * (r['captured'] - b) % p
        residues.append((cid, p, res))
    # CRT for subsets of size len(records)-nfault
    n = len(residues)
    def crt(sel):
        M = 1; x = 0
        for i in sel:
            _, p, r = residues[i]
            Mi = M * p
            # x_new = x + M * t where t = (r - x) * inv(M mod p) mod p
            t = (r - x) % p * pow(M % p, p - 2, p) % p
            x = x + M * t
            M = Mi
        return x, M
    limit = 1 << bit_limit
    sols = []
    for sel in itertools.combinations(range(n), n - nfault):
        x, M = crt(sel)
        if x < limit:
            # verify sha
            h = hashlib.sha256(x.to_bytes((bit_limit + 7)//8, 'big')).hexdigest()
            if h == cap['sha256']:
                sols.append((sel, x, M, h))
    assert len(sols) >= 1, 'no CRT solution with matching sha'
    sel, x, M, h = sols[0]
    sel_set = set(sel)
    bad_ids = sorted(residues[i][0] for i in range(n) if i not in sel_set)
    assert len(bad_ids) == nfault
    answer = str(x) + '|' + ','.join(bad_ids)
    return {
        'integer': x, 'bitlen': x.bit_length(), 'sha_ok': True,
        'bad_ids': bad_ids, 'nsolutions': len(sols), 'answer': answer,
        'crt_mod_bits': M.bit_length(),
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page6.json'))
    res = solve_note6(obj)
    print({k: v for k, v in res.items() if k != 'answer'})
    print('answer', res['answer'])
