#!/usr/bin/env python3
"""Challenge 45 "Joel's Tuning Fork": end-to-end reproducible solver.

Pipeline:
  1. decode_audio.py  -> native token (filter deconvolution + symbol templates + affine labels)
  2. notebook pages 1..18: decrypt page, run per-page solver -> canonical answer -> next page
  3. page 19 plaintext = flag
"""
import os, sys, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import notebook

SOLVERS = {
    1: 'page1_solve.py',
    2: 'page2_solve.py',
    3: 'page3_solve.py',
    4: 'page4_solve.py',
    5: 'page5_solve.py',
    6: 'page6_solve.py',
    7: 'page7_solve.py',
    8: 'page8_solve.py',
    9: 'page9_solve.py',
    10: 'page10_solve.py',
    11: 'page11_solve.py',
    12: 'page12_solve.py',
    13: 'page13_solve.py',
    14: 'page14_solve.py',
    15: 'page15_solve.py',
    16: 'page16_solve.py',
    17: 'page17_solve.py',
    18: 'page18_solve.py',
}

def run(script):
    print('\n=== running %s ===' % script, flush=True)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, script)], check=True)

def main():
    # 1. audio token
    run('decode_audio.py')
    prev = json.load(open(os.path.join(HERE, 'token.json')))['token']
    print('native token:', prev)

    # 2. notebook pages 1..18
    for n in range(1, 19):
        raw = notebook.get_page(n, prev)
        open(os.path.join(HERE, 'page%d.json' % n), 'wb').write(raw)
        print('\n--- page %d decrypted (%d bytes) ---' % (n, len(raw)), flush=True)
        run(SOLVERS[n])
        ans = json.load(open(os.path.join(HERE, 'page%d_answer.json' % n)))['answer']
        prev = ans
        print('page %d answer (%d chars): %s' % (n, len(ans), ans[:100] + ('...' if len(ans) > 100 else '')))

    # 3. final page
    flag = notebook.get_page(19, prev).decode()
    print('\nFLAG:', flag)
    json.dump({'flag': flag}, open(os.path.join(HERE, 'flag.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
