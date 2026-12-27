import json, subprocess, os
os.chdir('/home/thinh/ctf/bypassctf')
CK = open('dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def get(url):
    r = subprocess.run(['curl','-sS','--max-time','30','-A',UA,'-H',f'Cookie: {CK}', url], capture_output=True, text=True)
    return json.loads(r.stdout)
# find our team in scoreboard (paginated)
team = None
for page in range(1, 12):
    d = get(f'https://bypassctf.isdf.tech/api/v1/scoreboard?per_page=100&page={page}')
    rows = d.get('data') or []
    if not rows: break
    for row in rows:
        if row.get('name') == 'bk' or any(m.get('name') == 'hajjilla' for m in (row.get('members') or [])):
            team = row
            break
    if team: break
print("team:", team.get('name'), "pos", team.get('pos'), "score", team.get('score'))
solves = team.get('solves') or []
print("team solves:", len(solves))
# names of challenges
names = {}
try:
    # challenges API is gated; use scoreboard top10 entries? try challenges w/o auth
    names = {}
except Exception:
    pass
# load local dump of challenges list if present
for f in ('dumps/challenges_list_live.json',):
    if os.path.exists(f):
        try:
            d = json.load(open(f))
            data = d.get('data', d)
            for c in data:
                names[c['id']] = (c.get('name'), c.get('category'), c.get('value'))
        except Exception as e:
            print("local dump err", e)
snap_path = 'scratch/solved_ids.json'
prev = set(json.load(open(snap_path))) if os.path.exists(snap_path) else set()
final_ids = sorted({s['challenge_id'] for s in solves})
new = [cid for cid in final_ids if cid not in prev]
print("final solved:", len(final_ids), " previously recorded:", len(prev))
print("NEWLY SOLVED in final stretch:")
for cid in new:
    nm = names.get(cid, ('?', '?', '?'))
    when = [s['date'] for s in solves if s['challenge_id'] == cid]
    print(f"  ch{cid:<4d} {nm[0]:<40s} {str(nm[2]):>5}pt  at {when[0] if when else '?'}")
json.dump(final_ids, open('scratch/solved_ids.json', 'w'))
