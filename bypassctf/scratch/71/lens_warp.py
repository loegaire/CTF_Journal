import time, sys
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(3)
    cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
    print("cam:", bool(cam))
    if cam: cam.click(); time.sleep(2)
    inp=pg.query_selector('input.cB9M7')
    print("inp:", bool(inp))
    inp.click(); inp.fill(yurl); time.sleep(1)
    pg.keyboard.press('Enter')
    time.sleep(12)
    print("URL:", pg.url[:400])
    print("TITLE:", pg.title()[:150])
    txt=pg.inner_text('body')
    open('lens_warp_page.txt','w').write(txt)
    open('lens_warp_page.html','w').write(pg.content())
    print("TEXT len",len(txt))
    print(txt[:3000])
    pg.screenshot(path='lens_warp_page.png', full_page=False)
    b.close()
