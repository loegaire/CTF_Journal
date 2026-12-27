import sys, time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from submit_flag import submit

cands = [
 ('SCB', 'MKNF.7Z9'),
 ('SCB intl', 'NQWTD.MGV0'),
 ('BOSE', 'MKN7.W3F'),
 ('Fort', 'MKN5.P1B'),
 ('Stadium', 'MKN5.XNQ'),
 ('Chandi', 'MKNC.22V'),
]
for nm, code in cands:
    r = submit(71, 'BYPASS_CTF{' + code + '}')
    st = r.get('data', {}).get('status') if isinstance(r.get('data'), dict) else r
    print(st, nm, code)
    if st == 'ratelimited':
        time.sleep(50)
        r = submit(71, 'BYPASS_CTF{' + code + '}')
        st = r.get('data', {}).get('status') if isinstance(r.get('data'), dict) else r
        print(' retry:', st)
    if st in ('correct','already_solved'):
        print('GOT IT', nm, code)
        break
