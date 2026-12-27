import time, socket, binascii, sys, re
from playwright.sync_api import sync_playwright
FP='4722F09F4941067B93B273A8A03F6DAEE162C200'
imgurl=open('yurl.txt').read().strip()
q=sys.argv[1]
tag=sys.argv[2]
cookie=open('/tmp/tor_cookie','rb').read()
def ctl(cmd):
    s=socket.create_connection(('127.0.0.1',9051),timeout=10)
    s.sendall(b'AUTHENTICATE '+binascii.hexlify(cookie)+b'\r\n'); time.sleep(0.2); s.recv(200)
    s.sendall(cmd.encode()+b'\r\n'); time.sleep(0.3); r=s.recv(200); s.close(); return r
ctl(f'SETCONF ExitNodes={FP} StrictNodes=1'); ctl('SIGNAL NEWNYM'); time.sleep(4)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'socks5://127.0.0.1:9050'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/search?q=weather&hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(3)
    if 'unusual traffic' in pg.inner_text('body').lower(): print("warmup captcha"); sys.exit(1)
    pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=90000); time.sleep(3)
    pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]').click(timeout=15000); time.sleep(2)
    inp=pg.query_selector('input.cB9M7'); inp.click(); inp.fill(imgurl); time.sleep(1); pg.keyboard.press('Enter')
    for i in range(12):
        time.sleep(4)
        t=pg.inner_text('body')
        if 'unusual traffic' in t.lower(): print("CAPTCHA"); sys.exit(1)
        if len(t)>1000: break
    # find search box
    box=pg.query_selector('textarea[aria-label="Search"]') or pg.query_selector('textarea')
    print("box:", bool(box))
    box.click(); pg.keyboard.type(q); pg.keyboard.press('Enter'); time.sleep(12)
    t2=pg.inner_text('body')
    print("URL:", pg.url[:150]); print("TEXT len",len(t2))
    print(t2[:2500])
    open(f'lens_mm_{tag}.txt','w').write(t2); open(f'lens_mm_{tag}.html','w').write(pg.content()); pg.screenshot(path=f'lens_mm_{tag}.png')
    b.close()
