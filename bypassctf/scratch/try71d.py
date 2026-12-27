import sys, time, json, urllib.request
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from submit_flag import submit

def mapcode(lat, lon):
    u = f"https://api.mapcode.com/mapcode/json/codes/{lat},{lon}?territory=IND"
    with urllib.request.urlopen(u, timeout=30) as r:
        j = json.loads(r.read())
    return j.get('local',{}).get('mapcode')

# plus codes from Google Maps cards
cands = [
 ('Ravenshaw', 'FV7W+3X', '7MG7FV7W+3X'),
 ('HighCourt', 'FV75+W7P', '7MG7FV75+W7P'),
 ('NetajiMuseum', 'FVC8+2P', '7MG7FVC8+2P'),
 ('Maritime', 'FVHW+HFF', '7MG7FVHW+HFF'),
]
for nm, sc, full in cands:
    for c in ('BYPASS_CTF{'+sc+'}', 'BYPASS_CTF{'+full+'}'):
        r = submit(71, c)
        st = r.get('data', {}).get('status') if isinstance(r.get('data'), dict) else r
        print(st, nm, c)
        if st == 'ratelimited':
            time.sleep(50)
            r = submit(71, c)
            st = r.get('data', {}).get('status') if isinstance(r.get('data'), dict) else r
            print('  retry', st, c)
        if st in ('correct','already_solved'):
            sys.exit('FOUND '+c)
print('no luck')
