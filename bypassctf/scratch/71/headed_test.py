import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=False, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled','--start-maximized'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':900},
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/search?q=cuttack&hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(5)
    print("URL:", pg.url[:150]); print("TITLE:", pg.title()[:100])
    t=pg.inner_text('body')[:400].replace('\n',' | '); print("TEXT:", t)
    pg.screenshot(path='headed_test.png')
    b.close()
