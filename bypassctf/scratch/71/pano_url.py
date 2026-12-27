import time, urllib.parse
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    pg.goto('https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=18.5240,73.8715&heading=0&pitch=0', wait_until='domcontentloaded', timeout=60000)
    time.sleep(8)
    print("FINAL URL:", pg.url)
    print("DECODED:", urllib.parse.unquote(pg.url))
    b.close()
