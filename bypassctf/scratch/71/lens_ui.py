import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://lens.google.com/', wait_until='domcontentloaded', timeout=60000)
    time.sleep(4)
    print("URL:", pg.url[:150]); print("TITLE:", pg.title()[:100])
    print("TEXT:", pg.inner_text('body')[:500].replace('\n',' | '))
    pg.screenshot(path='lens_home.png')
    # find file input
    inputs = pg.query_selector_all('input[type=file]')
    print("file inputs:", len(inputs))
    if inputs:
        inputs[0].set_input_files('/home/thinh/ctf/bypassctf/scratch/71/wowww.png')
        time.sleep(10)
        print("after upload URL:", pg.url[:300])
        print("TITLE:", pg.title()[:120])
        txt=pg.inner_text('body')
        open('lens_ui_page.txt','w').write(txt)
        print("TEXT len", len(txt)); print(txt[:1500])
        pg.screenshot(path='lens_ui_page.png')
    b.close()
