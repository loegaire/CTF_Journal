import json, subprocess, os, re
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/152.0.0.0 Safari/537.36"
def get(url):
    r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', url], capture_output=True, text=True)
    return json.loads(r.stdout)
ch = get('https://bypassctf.isdf.tech/api/v1/challenges')['data']
for c in ch:
    d = get(f"https://bypassctf.isdf.tech/api/v1/challenges/{c['id']}")['data']
    desc = d.get('description', '') or ''
    if '4N5H-007' in desc:
        print("=" * 60)
        print(c['id'], c['name'], c['category'], c['value'], 'solves', c.get('solves'), 'solved', c.get('solved_by_me'))
        print(desc[:600].replace('\r', '').replace('\n', ' ')[:600])
