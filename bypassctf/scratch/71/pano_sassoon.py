import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--use-gl=swiftshader','--enable-webgl'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    for name,lat,lon,hd in [('sassoon',18.5240,73.8715,0),('mgroad',18.5155,73.8805,90),('pune_stn',18.5280,73.8740,270)]:
        pg.goto(f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}&heading={hd}&pitch=0', wait_until='domcontentloaded', timeout=60000)
        time.sleep(10)
        print("====",name, pg.url[:250])
        pg.screenshot(path=f'ps_{name}.png')
    b.close()
