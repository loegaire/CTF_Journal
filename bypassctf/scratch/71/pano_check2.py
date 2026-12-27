import time, sys
from playwright.sync_api import sync_playwright
pts=[('coep_ground',18.5280,73.8532,0),('coep_wellesley',18.5290,73.8520,90),('coep_west',18.5275,73.8510,180),('coep_north',18.5300,73.8545,0),('coep_blr',18.5295,73.8535,270)]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    for name,lat,lon,hd in pts:
        try:
            pg.goto(f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}&heading={hd}&pitch=0', wait_until='domcontentloaded', timeout=45000)
            time.sleep(7)
            u=pg.url
            print("====",name,"| panoURL:" , 'data=' in u, "|", u[:150])
            if 'data=' in u:
                pg.screenshot(path=f'pc2_{name}.png')
        except Exception as e: print(name,'ERR',repr(e)[:80])
    b.close()
