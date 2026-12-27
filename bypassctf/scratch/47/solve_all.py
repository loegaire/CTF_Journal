#!/usr/bin/env python3
"""End-to-end solver for BypassCTF #47 "Marlene's Ledger".

Reads the original artifact, computes the initial chain token, decrypts page by
page (verifying each page's embedded sha256), solves each page's puzzle,
and finally reads the raw flag from page 24.

Run: python3 -I /home/thinh/ctf/bypassctf/scratch/47/solve_all.py
"""
import os, sys, json, hashlib, hmac, struct, base64, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
import solve_note1, solve_note2, solve_note3, solve_note4, solve_note5, solve_note6
import solve_note7, solve_note8, solve_note9, solve_note10, solve_note11, solve_note12
import solve_note13, solve_note14, solve_note15, solve_note16, solve_note17, solve_note18
import solve_note19, solve_note20, solve_note21, solve_note22, solve_note23

SOLVERS = {
    1: solve_note1.solve_note1, 2: solve_note2.solve_note2, 3: solve_note3.solve_note3,
    4: solve_note4.solve_note4, 5: solve_note5.solve_note5, 6: solve_note6.solve_note6,
    7: solve_note7.solve_note7, 8: solve_note8.solve_note8, 9: solve_note9.solve_note9,
    10: solve_note10.solve_note10_full, 11: solve_note11.solve_note11,
    12: solve_note12.solve_note12, 13: solve_note13.solve_note13,
    14: solve_note14.solve_note14, 15: solve_note15.solve_note15_full,
    16: solve_note16.solve_note16, 17: solve_note17.solve_note17,
    18: solve_note18.solve_note18, 19: solve_note19.solve_note19,
    20: solve_note20.solve_note20, 21: solve_note21.solve_note21,
    22: solve_note22.solve_note22, 23: solve_note23.solve_note23_full,
}

def compute_initial_token():
    """Token = SHA256(compact ASCII JSON of the four solved calibration answers)."""
    M = [[97, 131, 32, 256, 22, 196], [122, 197, 201, 254, 231, 184],
         [20, 11, 114, 253, 60, 250], [134, 251, 138, 8, 246, 208]]
    coefs = [56577, 2498, 16265, 103, 62389, 62203, 61280]
    bad = [4, 6, 8, 12, 13]
    crt7 = 12888184656
    subset = [0, 1, 2, 3, 10, 11]
    arr = [M, [coefs, bad], crt7, subset]
    compact = json.dumps(arr, separators=(',', ':'))
    tok = hashlib.sha256(compact.encode()).hexdigest()
    assert tok == 'f7ddea4dabbab952353ab272d44057c3f9c67275041c56f4ec23fd01524f3cc2', tok
    return tok

def decrypt_raw(number, prev_answer):
    page = next(p for p in lib.PAGES if p['number'] == number)
    key = hashlib.sha256(prev_answer.encode() + lib.SALT).digest()
    body = base64.b64decode(page['body'])
    ks = b''; counter = 0
    while len(ks) < len(body):
        ks += hmac.new(key, struct.pack('>H', page['number']) + struct.pack('>I', counter),
                       hashlib.sha256).digest()
        counter += 1
    raw = zlib.decompress(bytes(a ^ b for a, b in zip(body, ks)))
    assert hashlib.sha256(raw).hexdigest() == page['sha256'], 'page %d sha mismatch' % number
    return raw

def extract_answer(n, res):
    if 'answer' in res:
        return res['answer']
    if 'message' in res:
        return res['message']
    raise KeyError('no answer in result for note %d' % n)

def main():
    prev = compute_initial_token()
    print('initial token:', prev)
    for n in range(1, 24):
        _, obj = lib.decrypt_page(n, prev)
        res = SOLVERS[n](obj)
        ans = extract_answer(n, res)
        print('note %2d -> %s' % (n, ans if len(ans) <= 120 else ans[:117] + '...'))
        prev = ans
    raw = decrypt_raw(24, prev)
    flag = raw.decode('utf-8')
    print('note 24 raw:', flag)
    assert flag.startswith('BYPASS_CTF{') and flag.endswith('}')
    print('FLAG:', flag)
    return flag

if __name__ == '__main__':
    main()
