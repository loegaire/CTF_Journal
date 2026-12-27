import sys, time
from playwright.sync_api import sync_playwright
pts=[('sassoon_b',18.5240,73.8715,0),('sassoon_c',18.5255,73.8695,180),('pune_stn',18.5280,73.8740,270),('naidu_guess',18.5295,73.8760,0)]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    for name,lat,lon,hd in pts:
        try:
            pg.goto(f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}&heading={hd}&pitch=0', wait_until='domcontentloaded', timeout=45000)
            time.sleep(8)
            print("====",name, pg.url[:160])
            pg.screenshot(path=f'pm2_{name}.png')
        except Exception as e: print(name,'ERR',repr(e)[:100])
    b.close()
