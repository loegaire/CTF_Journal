import json, subprocess, struct

CK = open('/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt').read().strip()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/152.0.0.0 Safari/537.36"
r = subprocess.run(['curl', '-sS', '--max-time', '30', '-A', UA, '-H', f'Cookie: {CK}',
                    'https://bypassctf.isdf.tech/api/v1/challenges/65'], capture_output=True, text=True)
d = json.loads(r.stdout)['data']
print(d['description'])
desc = d['description']
print("len desc", len(desc))

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
i = 8; delays = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        delays.append(dn)
    i += 12 + ln
vals = delays[9:]
# try index into description letters (strip html)
import re
txt = re.sub('<[^>]+>', '', desc).replace('\r', '')
txt = txt.replace('\n', ' ')
print("txt len", len(txt))
for base in (0, 1):
    s = ''.join(txt[v - base] if 0 <= v - base < len(txt) else '?' for v in vals)
    print("base", base, ":", s[:130])
