import time, sys, random, string
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
MAX=int(sys.argv[1]) if len(sys.argv)>1 else 8
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    for attempt in range(MAX):
        cred='u'+''.join(random.choices(string.ascii_lowercase+string.digits,k=8))
        print(f"===== attempt {attempt} cred={cred}", flush=True)
        ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            proxy={'server':'socks5://127.0.0.1:9050','username':cred,'password':'x'})
        ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=ctx.new_page()
        try:
            pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=90000); time.sleep(4)
            cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
            if not cam:
                print("  no cam; body:", pg.inner_text('body')[:150].replace('\n',' | ')); ctx.close(); continue
            cam.click(); time.sleep(2)
            inp=pg.query_selector('input.cB9M7')
            if not inp:
                print("  no input"); ctx.close(); continue
            inp.click(); inp.fill(yurl); time.sleep(1)
            pg.keyboard.press('Enter')
            time.sleep(14)
            t=pg.inner_text('body')
            print("  url:", pg.url[:120], "| title:", pg.title()[:80], "| len:", len(t))
            low=t.lower()
            if 'unusual traffic' in low or 'captcha' in low:
                print("  CAPTCHA"); ctx.close(); continue
            if 'image not found' in low:
                print("  IMAGE NOT FOUND (session mismatch)"); ctx.close(); continue
            print("  TEXT HEAD:", t[:800].replace('\n',' | '))
            open('tor_lens_success.txt','w').write(t); open('tor_lens_success.html','w').write(pg.content())
            pg.screenshot(path='tor_lens_success.png', full_page=False)
            pg.screenshot(path='tor_lens_success_full.png', full_page=True)
            print("  SAVED SUCCESS"); ctx.close(); break
        except Exception as e:
            print("  ERR", repr(e)[:200])
            try: ctx.close()
            except: pass
    b.close()
