import json, hashlib

def solve_note22(obj):
    ev = obj['evidence'][0]['json']
    p = ev['p']; coeffs = ev['coefficients']
    deg = len(coeffs) - 1
    assert coeffs[-1] % p == 1, 'monic expected'
    roots = []
    for x in range(p):
        r = 0
        for c in reversed(coeffs):
            r = (r * x + c) % p
        if r == 0:
            roots.append(x)
    roots.sort()
    ans = ','.join(map(str, roots))
    sha_ok = hashlib.sha256(ans.encode()).hexdigest() == ev['answer_sha256']
    return {'roots': roots, 'n_roots': len(roots), 'answer': ans, 'sha_ok': sha_ok}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page22.json'))
    res = solve_note22(obj)
    print('n_roots', res['n_roots'])
    print('roots', res['roots'])
    print('answer', res['answer'])
    print('sha_ok', res['sha_ok'])
