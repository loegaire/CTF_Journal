import json, subprocess, os
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def get(url):
    r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', url], capture_output=True, text=True)
    return json.loads(r.stdout)
me = get('https://bypassctf.isdf.tech/api/v1/users/me')
print("me keys:", list(me.get('data', {}).keys())[:20])
print(str(me.get('data', {}).get('solved'))[:300])
ch = get('https://bypassctf.isdf.tech/api/v1/challenges')['data']
print("challenge keys:", list(ch[0].keys()))
print(json.dumps(ch[0])[:500])
