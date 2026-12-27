import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':900},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/search?q=cuttack&hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(5)
    print("URL:", pg.url[:150]); print("TITLE:", pg.title()[:100])
    t=pg.inner_text('body')[:500].replace('\n',' | '); print("TEXT:", t)
    pg.screenshot(path='warp_test.png')
    b.close()
