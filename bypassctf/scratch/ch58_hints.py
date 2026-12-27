import json, subprocess, os
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/152.0.0.0 Safari/537.36"
def get(url):
    r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', url], capture_output=True, text=True)
    return r.stdout
d = json.loads(get('https://bypassctf.isdf.tech/api/v1/challenges/58'))['data']
print("keys:", list(d.keys()))
print("hints:", json.dumps(d.get('hints'))[:500])
print(get('https://bypassctf.isdf.tech/api/v1/hints?challenge_id=58')[:1000])
print(get('https://bypassctf.isdf.tech/api/v1/challenges/58/hints')[:500])
