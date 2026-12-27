import json, subprocess, os, sys
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
ids = [int(x) for x in sys.argv[1:]]
for cid in ids:
    r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', f'https://bypassctf.isdf.tech/api/v1/challenges/{cid}'], capture_output=True, text=True)
    d = json.loads(r.stdout)['data']
    print("="*70)
    print(cid, d.get('name'), '|', d.get('category'), d.get('value'), 'pt |', d.get('solves'), 'solves')
    print(d.get('description', '')[:1200])
    fl = d.get('files') or []
    names = []
    for f in fl:
        names.append(f if isinstance(f, str) else f.get('name'))
    print("files:", names)
