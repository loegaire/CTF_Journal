import json, subprocess, os, sys
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
cid = sys.argv[1]
r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', f'https://bypassctf.isdf.tech/api/v1/challenges/{cid}'], capture_output=True, text=True)
d = json.loads(r.stdout)['data']
os.makedirs(f'artifacts/ch{cid}', exist_ok=True)
for f in d.get('files') or []:
    url = f if isinstance(f, str) else f.get('url') or f.get('name')
    if url.startswith('/'):
        url = 'https://bypassctf.isdf.tech' + url
    name = url.split('/')[-1].split('?')[0]
    out = f'artifacts/ch{cid}/{name}'
    subprocess.run(['curl','-sS','-L','--max-time','120','-A',UA,'-H',f'Cookie: {CK}','-o',out,url])
    print("downloaded", out, os.path.getsize(out))
