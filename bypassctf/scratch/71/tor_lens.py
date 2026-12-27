import time, sys
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
mode=sys.argv[1] if len(sys.argv)>1 else 'url'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'socks5://127.0.0.1:9050'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=90000); time.sleep(4)
    cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
    print("cam:",bool(cam))
    if cam: cam.click(); time.sleep(2)
    if mode=='url':
        inp=pg.query_selector('input.cB9M7'); inp.click(); inp.fill(yurl); time.sleep(1)
        pg.keyboard.press('Enter')
    else:
        ins=pg.query_selector_all('input[type=file]')
        print("file inputs:",len(ins))
        ins[0].set_input_files('/home/thinh/ctf/bypassctf/scratch/71/wowww.png')
        time.sleep(3)
    time.sleep(15)
    print("URL:", pg.url[:300]); print("TITLE:", pg.title()[:120])
    t=pg.inner_text('body'); open('tor_lens_page.txt','w').write(t); open('tor_lens_page.html','w').write(pg.content())
    print("TEXT len",len(t)); print(t[:2000])
    pg.screenshot(path='tor_lens_page.png')
    b.close()
