import json
from collections import defaultdict

def solve_note7(obj):
    ev = obj['evidence'][0]['json']
    symbols = ev['symbols']
    terms = ev['terminals']
    leaf_costs = ev['leaf_costs']
    rules = ev['rules']
    root = ev['root']
    n = len(terms)
    # Map (parent,left,right) -> min cost
    rule_cost = {}
    for par, l, r, c in rules:
        k = (par, l, r)
        if k not in rule_cost or c < rule_cost[k]:
            rule_cost[k] = c
    rules_by_span = defaultdict(list)
    for (par, l, r), c in rule_cost.items():
        rules_by_span[(l, r)].append((par, c))

    # dp[i][j][sym] = (cost, serialization)
    dp = [[{} for _ in range(n + 1)] for _ in range(n)]
    for i, t in enumerate(terms):
        for s in symbols:
            dp[i][i + 1][s] = (leaf_costs[s][t], '%s(%d)' % (s, t))
    INF = None
    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length
            cell = dp[i][j]
            for k in range(i + 1, j):
                left_cell = dp[i][k]; right_cell = dp[k][j]
                if not left_cell or not right_cell: continue
                for l, (lc, ls) in left_cell.items():
                    for r, (rc, rs) in right_cell.items():
                        for par, c in rules_by_span.get((l, r), []):
                            total = lc + rc + c
                            ser = '%s(%s,%s)' % (par, ls, rs)
                            cur = cell.get(par)
                            if cur is None or total < cur[0] or (total == cur[0] and ser < cur[1]):
                                cell[par] = (total, ser)
    assert root in dp[0][n], 'no parse'
    cost, tree = dp[0][n][root]
    answer = '%d|%s' % (cost, tree)
    return {'cost': cost, 'tree': tree, 'answer': answer}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page7.json'))
    res = solve_note7(obj)
    print('COST', res['cost'])
    print('TREE', res['tree'])
    print('len', len(res['tree']))
