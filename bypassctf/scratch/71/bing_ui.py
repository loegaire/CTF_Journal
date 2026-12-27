import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.bing.com/visualsearch', wait_until='domcontentloaded', timeout=60000)
    time.sleep(4)
    print("URL0:", pg.url[:200]); print("TITLE0:", pg.title()[:100])
    print("TEXT0:", pg.inner_text('body')[:300].replace('\n',' | '))
    inputs=pg.query_selector_all('input[type=file]')
    print("file inputs:", len(inputs))
    if inputs:
        inputs[0].set_input_files('/home/thinh/ctf/bypassctf/scratch/71/wowww.png')
        time.sleep(12)
        print("URL1:", pg.url[:400]); print("TITLE1:", pg.title()[:120])
        txt=pg.inner_text('body'); open('bing_ui_page.txt','w').write(txt); open('bing_ui_page.html','w').write(pg.content())
        print("TEXT len",len(txt)); print(txt[:2500])
        pg.screenshot(path='bing_ui_page.png')
    b.close()
