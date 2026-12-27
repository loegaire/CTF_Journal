import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled','--dns-result-order=ipv4first'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'socks5://127.0.0.1:40000'})
    pg=ctx.new_page()
    for u in ['https://api64.ipify.org','https://www.google.com/search?q=cuttack&hl=en']:
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=45000); time.sleep(3)
            print("URL:",u,"| title:",pg.title()[:60],"| text:",pg.inner_text('body')[:120].replace('\n',' | '))
        except Exception as e: print("ERR",repr(e)[:150])
    b.close()
