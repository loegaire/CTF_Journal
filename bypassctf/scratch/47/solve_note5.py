import json
from collections import Counter, defaultdict

def solve_note5(obj):
    ev = obj['evidence'][0]['json']
    p = ev['modulus']
    anchor_node, anchor_phase = ev['anchor']
    nodes = ev['nodes']
    readings = ev['readings']
    nfaults = ev['faults']
    idx = {n: i for i, n in enumerate(nodes)}
    n = len(nodes)
    # Build directed d(a,b) = phase[b]-phase[a] from each reading; store reading index too.
    d = {}
    for ri, r in enumerate(readings):
        a, b, delta = r['a'], r['b'], r['delta'] % p
        d[(a, b)] = (delta, ri)
        d[(b, a)] = ((-delta) % p, ri)
    # Initial estimate by mode of anchor->u->v two-hop paths
    phases = {anchor_node: anchor_phase % p}
    for v in nodes:
        if v == anchor_node: continue
        est = Counter()
        # direct
        est[anchor_phase + d[(anchor_node, v)][0]] += 1
        for u in nodes:
            if u == anchor_node or u == v: continue
            e1 = d[(anchor_node, u)][0]; e2 = d[(u, v)][0]
            est[(anchor_phase + e1 + e2) % p] += 1
        val, cnt = est.most_common(1)[0]
        phases[v] = val % p
    # Iterative refinement: coordinate ascent maximizing agreement
    def agree_count(ph):
        c = 0
        for r in readings:
            if (ph[r['b']] - ph[r['a']]) % p == r['delta'] % p:
                c += 1
        return c
    # local search: for each node, try candidate values from incident edges given neighbors
    changed = True
    it = 0
    while changed and it < 20:
        changed = False; it += 1
        for v in nodes:
            if v == anchor_node: continue
            cand = Counter()
            for r in readings:
                a, b = r['a'], r['b']
                if a == v:
                    cand[(phases[b] - r['delta']) % p] += 1  # delta = ph[b]-ph[v]
                elif b == v:
                    cand[(phases[a] + r['delta']) % p] += 1  # delta = ph[v]-ph[a]
            best_val, best_cnt = cand.most_common(1)[0]
            if best_val != phases[v]:
                # check global agreement improvement
                old = phases[v]
                oldc = sum(1 for r in readings if r['a']==v or r['b']==v)
                phases[v] = best_val
                changed = True
    # Count inliers/faults
    good_edges = []; bad_edges = []
    for ri, r in enumerate(readings):
        if (phases[r['b']] - phases[r['a']]) % p == r['delta'] % p:
            good_edges.append(ri)
        else:
            bad_edges.append(ri)
    bad_ids = sorted(readings[i]['id'] for i in bad_edges)
    phase_list = [phases[x] % p for x in nodes]
    answer = ','.join(map(str, phase_list)) + '|' + ','.join(bad_ids)
    return {
        'n_good': len(good_edges), 'n_bad': len(bad_edges), 'faults_expected': nfaults,
        'good_ok': len(good_edges) == len(readings) - nfaults,
        'bad_ids': bad_ids, 'phases': phase_list, 'answer': answer,
        'iterations': it,
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page5.json'))
    res = solve_note5(obj)
    print('good', res['n_good'], 'bad', res['n_bad'], 'expected bad', res['faults_expected'], 'good_ok', res['good_ok'])
    print('phases', res['phases'])
    print('n bad ids', len(res['bad_ids']))
    print('answer head', res['answer'][:200])
