import time, socket, binascii, sys, re
from playwright.sync_api import sync_playwright

FP='4722F09F4941067B93B273A8A03F6DAEE162C200'
imgurl=sys.argv[1]  # public image URL
tag=sys.argv[2] if len(sys.argv)>2 else 'run'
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
    try:
        pg.goto('https://www.google.com/search?q=weather&hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(3)
        wt=pg.inner_text('body'); wcap='unusual traffic' in wt.lower()
        print("warmup captcha:", wcap, "| title:", pg.title()[:60])
        if wcap:
            m=re.search(r'IP address: ([0-9a-f:.]+)', wt); print("warmup IP:", m.group(1) if m else '?'); sys.exit(2)
        pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=90000); time.sleep(3)
        cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
        print("cam:",bool(cam))
        cam.click(timeout=15000); time.sleep(2)
        inp=pg.query_selector('input.cB9M7'); inp.click(); inp.fill(imgurl); time.sleep(1)
        pg.keyboard.press('Enter'); time.sleep(12)
        t=pg.inner_text('body'); low=t.lower()
        print("URL:", pg.url[:120]); print("TITLE:", pg.title()[:80]); print("len",len(t))
        if 'unusual traffic' in low:
            m=re.search(r'IP address: ([0-9a-f:.]+)', t); print("CAPTCHA ip:", m.group(1) if m else '?'); sys.exit(1)
        open(f'lens_{tag}_all.txt','w').write(t); open(f'lens_{tag}_all.html','w').write(pg.content())
        pg.screenshot(path=f'lens_{tag}_all.png')
        # click Exact matches tab
        try:
            el=pg.get_by_text('Exact matches', exact=True).first
            el.click(timeout=8000); time.sleep(5)
            t2=pg.inner_text('body')
            print("=== EXACT MATCHES TAB len",len(t2)); print(t2[:1500])
            open(f'lens_{tag}_exact.txt','w').write(t2); open(f'lens_{tag}_exact.html','w').write(pg.content())
            pg.screenshot(path=f'lens_{tag}_exact.png')
        except Exception as e:
            print("exact tab err", repr(e)[:150])
    except Exception as e:
        print("ERR", repr(e)[:200])
    b.close()
