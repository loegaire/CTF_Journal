import sys, time, re
from playwright.sync_api import sync_playwright
q=sys.argv[1]
out=sys.argv[2] if len(sys.argv)>2 else 'maps'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':900},
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/maps/search/'+q.replace(' ','+')+'?hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(6)
    print("URL:", pg.url[:300]); print("TITLE:", pg.title()[:120])
    t=pg.inner_text('body')
    open(out+'_text.txt','w').write(t)
    print(t[:1500])
    pg.screenshot(path=out+'_shot.png')
    b.close()
