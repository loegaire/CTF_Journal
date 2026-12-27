import sys, time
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
    'Maritime': 'FVHW+HFF',
    'ClockTower': 'FV8P+3C6',
}
correct = False
for nm, code in places.items():
    full = '7MG7' + code  # 7MG7FVCV+P5
    for tag, c in ((nm+' full', 'BYPASS_CTF{' + full + '}'), (nm+' full2', 'BYPASS_CTF{' + code.replace('+','') + '}') if False else (nm+' spaced', 'BYPASS_CTF{' + code + ' Kataka}')):
        if 'spaced' in tag and nm not in ('SCB','Fort'): continue
        r = submit(71, c)
        st = r.get('data', {}).get('status') if isinstance(r.get('data'), dict) else r
        print(st, tag, c)
        if st == 'ratelimited':
            print('rate limited, sleeping')
            time.sleep(45)
        if st in ('correct','already_solved'):
            correct = True
            break
    if correct: break
print('done', correct)
