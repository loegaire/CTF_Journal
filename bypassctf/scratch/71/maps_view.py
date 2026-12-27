import sys, time
from playwright.sync_api import sync_playwright
lat,lon,z=sys.argv[1],sys.argv[2],sys.argv[3]
out=sys.argv[4]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':950})
    pg=ctx.new_page()
    pg.goto(f'https://www.google.com/maps/@{lat},{lon},{z}z?hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(7)
    print("URL:",pg.url[:200])
    pg.screenshot(path=out)
    t=pg.inner_text('body')
    open(out+'.txt','w').write(t)
    print(t[:1200])
    b.close()
