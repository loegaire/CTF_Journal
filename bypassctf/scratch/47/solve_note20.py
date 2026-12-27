import json, hashlib, math

def solve_note20(obj):
    ev = obj['evidence'][0]['json']
    p = ev['p']; g = 3; n = 65536
    cal = ev['calibration']; target = ev['target']
    # BSGS discrete log base 3 mod 65537 (order 65536 = 2^16)
    m = math.isqrt(n) + 1
    table = {}
    e = 1
    for j in range(m):
        if e not in table: table[e] = j
        e = e * g % p
    factor = pow(g, -m, p)
    def dlog(h):
        gam = h % p
        for i in range(m + 1):
            if gam in table: return (i * m + table[gam]) % n
            gam = gam * factor % p
        raise ValueError('not in subgroup')
    exps = [dlog(x[1]) for x in cal]
    assert all(e % 2 == 1 for e in exps), 'exponents must be odd'
    # model: target[j] = pow(symbol_ascii, e[j mod 8], p)
    # since e odd it is invertible mod 65536; symbol = target^(e^-1 mod 65536)
    vals = [pow(target[j], pow(exps[j % 8], -1, n), p) for j in range(len(target))]
    msg = bytes(vals)
    sha_ok = hashlib.sha256(msg).hexdigest() == ev['answer_sha256']
    return {'exponents': exps, 'message': msg.decode('latin1'), 'sha_ok': sha_ok,
            'answer': msg.decode('latin1')}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page20.json'))
    res = solve_note20(obj)
    print('exponents', res['exponents'])
    print('message', res['message'])
    print('sha_ok', res['sha_ok'])
