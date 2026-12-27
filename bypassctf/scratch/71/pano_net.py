import time
from playwright.sync_api import sync_playwright
reqs=[]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    pg.on('request', lambda r: reqs.append(r.url))
    pg.goto('https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=18.5240,73.8715&heading=0&pitch=0', wait_until='domcontentloaded', timeout=60000)
    time.sleep(15)
    print("FINAL:", pg.url[:200])
    for u in reqs:
        if 'streetview' in u or 'pano' in u or 'cbk' in u or 'tile' in u:
            print("REQ:", u[:300])
    b.close()
