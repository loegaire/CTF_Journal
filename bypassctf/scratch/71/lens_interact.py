import time, socket, binascii, sys, re
from playwright.sync_api import sync_playwright
FP='4722F09F4941067B93B273A8A03F6DAEE162C200'
imgurl=open('yurl.txt').read().strip()
cookie=open('/tmp/tor_cookie','rb').read()
def ctl(cmd):
    s=socket.create_connection(('127.0.0.1',9051),timeout=10)
    s.sendall(b'AUTHENTICATE '+binascii.hexlify(cookie)+b'\r\n'); time.sleep(0.2); s.recv(200)
    s.sendall(cmd.encode()+b'\r\n'); time.sleep(0.3); r=s.recv(200); s.close(); return r
print("ctl:", ctl(f'SETCONF ExitNodes={FP} StrictNodes=1').strip(), ctl('SIGNAL NEWNYM').strip())
time.sleep(4)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'socks5://127.0.0.1:9050'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/search?q=weather&hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(3)
    wt=pg.inner_text('body')
    if 'unusual traffic' in wt.lower(): print("warmup captcha"); sys.exit(1)
    pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=90000); time.sleep(3)
    pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]').click(timeout=15000); time.sleep(2)
    inp=pg.query_selector('input.cB9M7'); inp.click(); inp.fill(imgurl); time.sleep(1); pg.keyboard.press('Enter'); time.sleep(12)
    t=pg.inner_text('body')
    if 'unusual traffic' in t.lower(): print("CAPTCHA"); sys.exit(1)
    print("RESULTS loaded. len", len(t))
    # list buttons/labels within the image panel
    labels=pg.evaluate('''() => Array.from(document.querySelectorAll('button,[role=button]')).map(e=>({l:e.getAttribute('aria-label')||e.innerText||'', vis:!!(e.offsetWidth||e.offsetHeight)})).filter(x=>x.vis).slice(0,40)''')
    for x in labels: print("BTN:", x['l'][:80])
    # try Translate
    try:
        btn=pg.query_selector('[aria-label*="Translate" i], [aria-label*="text" i]')
        print("translate btn:", bool(btn), btn.get_attribute('aria-label') if btn else '')
        if btn:
            btn.click(timeout=10000); time.sleep(6)
            t2=pg.inner_text('body'); print("AFTER TRANSLATE len",len(t2)); print(t2[:1200])
            open('lens_translate.txt','w').write(t2); open('lens_translate.html','w').write(pg.content()); pg.screenshot(path='lens_translate.png')
    except Exception as e: print("translate err", repr(e)[:120])
    # Try the search box with text
    try:
        box=pg.query_selector('textarea[aria-label*="search" i], textarea, input[aria-label*="search" i]')
        print("searchbox:", bool(box), box.get_attribute('aria-label') if box else '')
        if box:
            import sys as _s; _q=_s.argv[1] if len(_s.argv)>1 else "where is this place"; box.click(); pg.keyboard.type(_q); pg.keyboard.press('Enter'); time.sleep(14)
            t3=pg.inner_text('body'); print("AFTER QUERY len",len(t3)); print(t3[:2500])
            open('lens_query.txt','w').write(t3); open('lens_query.html','w').write(pg.content()); pg.screenshot(path='lens_query.png')
    except Exception as e: print("query err", repr(e)[:120])
    b.close()
