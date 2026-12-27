import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':900}, user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    for url in ['https://www.google.com/search?q=cuttack&hl=en','https://www.google.com/maps/search/SCB+Medical+College+Cuttack?hl=en']:
        try:
            pg.goto(url, wait_until='domcontentloaded', timeout=45000)
            time.sleep(4)
            print("URL:",pg.url[:120])
            print("TITLE:",pg.title()[:100])
            t=pg.inner_text('body')[:400].replace('\n',' | ')
            print("TEXT:",t)
            print('---')
        except Exception as e:
            print("ERR",repr(e)[:150])
    b.close()
