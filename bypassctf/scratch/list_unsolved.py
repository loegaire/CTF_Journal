import json, subprocess, os
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', 'https://bypassctf.isdf.tech/api/v1/challenges'], capture_output=True, text=True)
ch = json.loads(r.stdout)['data']
open_list = [(c.get('value',0), c['category'], c['id'], c['name'], c.get('solves',0)) for c in ch if not c.get('solved_by_me')]
open_list.sort()
print("unsolved:", len(open_list), "of", len(ch))
for v, cat, cid, name, sol in open_list:
    print(f"{v:5d} {cat:18s} ch{cid:<4d} {name:42s} solves={sol}")
