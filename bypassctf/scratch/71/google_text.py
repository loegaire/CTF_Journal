import sys, time
from playwright.sync_api import sync_playwright
q=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':900},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/search?q='+q.replace(' ','+')+'&hl=en&num=20', wait_until='domcontentloaded', timeout=60000); time.sleep(4)
    t=pg.inner_text('body')
    if 'unusual traffic' in t.lower(): print("CAPTCHA"); sys.exit(1)
    print("URL:",pg.url[:120]); print(t[:3000])
    b.close()
