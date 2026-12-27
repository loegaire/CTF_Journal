import sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from submit_flag import submit

places = {
    'SCB': 'FVCV+P5',
    'Stadium': 'FVJ9+9C',
    'Fort': 'FVM8+R37',
    'Chandi': 'FVG7+V2',
    'BOSE': 'FVHV+4V',
    'Ashram': 'FVHJ+GGJ',
    'Hostel': 'FVGV+QCR',
}
cands = []
for nm, code in places.items():
    full = '7MG7' + code.replace('+', '')
    cands.append((nm, 'BYPASS_CTF{' + code + '}'))
    cands.append((nm + ' full', 'BYPASS_CTF{' + full + '}'))
correct = False
for nm, c in cands:
    r = submit(71, c)
    st = r.get('data', {}).get('status') if isinstance(r.get('data'), dict) else r
    print(st, nm, c)
    if st in ('correct', 'already_solved'):
        correct = True
        break
print('done', correct)
