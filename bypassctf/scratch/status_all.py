import json, subprocess, os
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def get(url):
    r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', url], capture_output=True, text=True)
    return json.loads(r.stdout)
ch = get('https://bypassctf.isdf.tech/api/v1/challenges')['data']
me = get('https://bypassctf.isdf.tech/api/v1/users/me')['data']
print("user:", me.get('name'), "score:", me.get('score'), "place:", me.get('place'))
solved = [c for c in ch if c.get('solved_by_me')]
uns = [c for c in ch if not c.get('solved_by_me')]
print(f"solved {len(solved)} / {len(ch)}")
print("\n-- SOLVED --")
for c in sorted(solved, key=lambda x: x['id']):
    print(f"  ch{c['id']:<4d} {c['category']:<18s} {c['value']:>4d}pt {c['name']}")
print("\n-- UNSOLVED (sorted by points) --")
for c in sorted(uns, key=lambda x: (x.get('value', 0), x['id'])):
    print(f"  ch{c['id']:<4d} {c['category']:<18s} {c['value']:>4d}pt {c['name']:<42s} solves={c.get('solves')}")
