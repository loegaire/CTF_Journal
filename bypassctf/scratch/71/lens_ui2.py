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
    print("URL0:", pg.url[:150], "| TITLE:", pg.title()[:80])
    # open lens dialog by clicking camera icon maybe; try direct input presence
    html=pg.content()
    # find input for image url
    found=False
    for sel in ['input[placeholder*="link"]','input[placeholder*="URL"]','input[placeholder*="Dán"]','input[type=text]','textarea']:
        els=pg.query_selector_all(sel)
        print(sel, len(els))
    # click lens camera button: aria-label maybe 'Search by image' / 'Tìm bằng hình ảnh'
    try:
        cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i], div[aria-label*="hình ảnh" i], button[aria-label*="hình ảnh" i]')
        print("cam found:", bool(cam))
        if cam: cam.click(); time.sleep(2)
    except Exception as e: print('camclick err',e)
    pg.screenshot(path='lens2_dialog.png')
    inputs=pg.query_selector_all('input[type=text], textarea')
    print("text inputs now:", len(inputs))
    target=None
    for i in inputs:
        ph=(i.get_attribute('placeholder') or '')
        print("  input ph:", ph)
        if 'link' in ph.lower() or 'liên kết' in ph.lower() or 'url' in ph.lower() or 'dán' in ph.lower():
            target=i
    if target is None and inputs: target=inputs[-1]
    if target:
        target.click(); target.fill(yurl); time.sleep(1)
        # press Enter or click search button
        pg.keyboard.press('Enter')
        time.sleep(10)
        print("URL1:", pg.url[:300])
        print("TITLE1:", pg.title()[:120])
        txt=pg.inner_text('body')
        open('lens2_page.txt','w').write(txt)
        open('lens2_page.html','w').write(pg.content())
        print("TEXT len",len(txt)); print(txt[:1500])
        pg.screenshot(path='lens2_page.png')
    b.close()
