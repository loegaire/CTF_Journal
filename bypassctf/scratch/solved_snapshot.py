import json, subprocess, os
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', 'https://bypassctf.isdf.tech/api/v1/challenges'], capture_output=True, text=True)
ch = json.loads(r.stdout)['data']
solved = {c['id']: c for c in ch if c.get('solved_by_me')}
snap_path = 'scratch/solved_ids.json'
prev = {}
if os.path.exists(snap_path):
    prev = json.load(open(snap_path))
new = sorted(set(solved) - set(prev))
gone = sorted(set(prev) - set(solved))
me = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', 'https://bypassctf.isdf.tech/api/v1/users/me'], capture_output=True, text=True)
med = json.loads(me.stdout)['data']
print(f"score={med.get('score')} place={med.get('place')} solved={len(solved)}/{len(ch)}")
if new:
    print("NEWLY SOLVED:")
    for cid in new:
        c = solved[cid]
        print(f"  ch{cid:<4d} {c['category']:<18s} {c['value']:>4d}pt {c['name']}")
else:
    print("no new solves since last snapshot")
if gone:
    print("no-longer-solved (reset?):", gone)
json.dump(sorted(solved), open(snap_path, 'w'))
uns = [c for c in ch if not c.get('solved_by_me')]
print(f"unsolved now {len(uns)}: " + ", ".join(f"ch{c['id']}" for c in sorted(uns, key=lambda x: x['id'])))
