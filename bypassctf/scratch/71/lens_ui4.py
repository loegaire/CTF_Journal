import time
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(3)
    cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
    if cam: cam.click(); time.sleep(2)
    inp=pg.query_selector('input.cB9M7')
    print("inp:", bool(inp))
    inp.click(); inp.fill(yurl); time.sleep(1)
    print("val:", inp.input_value()[:80])
    pg.keyboard.press('Enter')
    time.sleep(3)
    print("URL after enter:", pg.url[:300])
    # if still on images, click Search button
    if 'google.com' in pg.url and 'search' not in pg.url:
        btns=pg.query_selector_all('input[type=submit]')
        for bt in btns:
            if bt.is_visible(): bt.click(); break
        time.sleep(8)
    for _ in range(3):
        time.sleep(4)
    print("URL final:", pg.url[:400])
    print("TITLE:", pg.title()[:120])
    txt=pg.inner_text('body'); open('lens4_page.txt','w').write(txt); open('lens4_page.html','w').write(pg.content())
    print("TEXT len",len(txt)); print(txt[:2500])
    pg.screenshot(path='lens4_page.png')
    b.close()
