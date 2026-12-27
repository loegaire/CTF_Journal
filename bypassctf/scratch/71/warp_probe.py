import time
from playwright.sync_api import sync_playwright
urls=['https://www.google.com/search?q=cuttack&hl=en',
      'https://www.google.com/search?q=barabati+stadium&hl=en',
      'https://www.google.com/search?tbm=isch&q=cuttack&hl=en']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':900},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    for u in urls:
        pg=ctx.new_page()
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000)
            time.sleep(4)
            t=pg.inner_text('body')
            cap='unusual traffic' in t
            print("URL:",u,"| title:",pg.title()[:60],"| captcha:",cap,"| first:",t[:120].replace('\n',' | '))
            if cap:
                import re
                m=re.search(r'IP address: ([0-9a-f:.]+)', t); print("   captcha IP:", m.group(1) if m else '?')
        except Exception as e:
            print("ERR",u,repr(e)[:120])
        pg.close()
    b.close()
