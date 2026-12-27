import time, re
from playwright.sync_api import sync_playwright
keys=set()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    pg.on('request', lambda r: [keys.add(m) for m in re.findall(r'key=(AIza[0-9A-Za-z_\-]+)', r.url)])
    pg.goto('https://www.google.com/maps/search/COEP+Ground+Pune?hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(8)
    pg.goto('https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=18.5240,73.8715&heading=0&pitch=0', wait_until='domcontentloaded', timeout=60000)
    time.sleep(5)
    html=pg.content()
    keys.update(re.findall(r'AIza[0-9A-Za-z_\-]{20,}', html))
    b.close()
print("KEYS:", list(keys))
open('maps_keys.txt','w').write('\n'.join(keys))
