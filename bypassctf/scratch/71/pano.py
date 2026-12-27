import sys, time, json
from playwright.sync_api import sync_playwright

lat,lon,heading = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
out = sys.argv[4] if len(sys.argv)>4 else 'pano.png'
url=f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}&heading={heading}&pitch=0'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':800}, user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto(url, wait_until='domcontentloaded', timeout=60000)
    time.sleep(7)
    print("URL:", pg.url[:300])
    print("TITLE:", pg.title()[:120])
    txt=pg.inner_text('body')[:300].replace('\n',' | ')
    print("TEXT:", txt)
    pg.screenshot(path=out)
    b.close()
