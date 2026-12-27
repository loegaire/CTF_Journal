import json, hashlib

def solve_note9(obj):
    ev = obj['evidence'][0]['json']
    weights = ev['weights']; target_w = ev['sum']; target_c = ev['check']
    n = len(weights)
    assert n == 34
    half = n // 2
    def enum_half(idxs):
        res = []
        m = len(idxs)
        # iterative DP over subsets: (count, cube, weight, mask)
        states = [(0, 0, 0, 0)]
        for bit, i in enumerate(idxs):
            w = weights[i]; c = (i + 1) ** 3
            new = []
            for (cnt, cs, ws, mask) in states:
                new.append((cnt, cs, ws, mask))
                new.append((cnt + 1, cs + c, ws + w, mask | (1 << bit)))
            states = new
        return states, m
    left_states, ml = enum_half(list(range(half)))
    right_states, mr = enum_half(list(range(half, n)))
    # index right by (count, cube) -> dict weight -> mask
    from collections import defaultdict
    rindex = defaultdict(dict)
    for cnt, cs, ws, mask in right_states:
        rindex[(cnt, cs)][ws] = mask
    sols = []
    for cnt, cs, ws, mask in left_states:
        need = (15 - cnt, target_c - cs)
        if need[0] < 0 or need[0] > mr: continue
        d = rindex.get(need)
        if not d: continue
        nw = target_w - ws
        if nw in d:
            lmask = mask; rmask = d[nw]
            sel = [i for i in range(half) if (lmask >> i) & 1] + [half + i for i in range(mr) if (rmask >> i) & 1]
            sols.append(sel)
    sel = sols[0]
    assert len(sel) == 15
    assert sum(weights[i] for i in sel) == target_w
    assert sum((i+1)**3 for i in sel) == target_c
    ans = ','.join(map(str, sorted(sel)))
    variants = {
        'ascii': ans.encode(),
        'ascii_nl': (ans + '\n').encode(),
        'json_list': json.dumps(sorted(sel), separators=(',', ':')).encode(),
    }
    matched = [k for k, v in variants.items() if hashlib.sha256(v).hexdigest() == ev['answer_sha256']]
    return {'solutions': sols, 'n_solutions': len(sols), 'selected': sorted(sel), 'answer': ans,
            'sha_match': matched, 'expected_sha': ev['answer_sha256']}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page9.json'))
    res = solve_note9(obj)
    print('n_solutions', res['n_solutions'])
    for s in res['solutions']:
        print(sorted(s))
    print('answer', res['answer'])
    print('sha_match', res['sha_match'])
