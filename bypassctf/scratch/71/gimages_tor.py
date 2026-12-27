import sys, time, socket, binascii
from playwright.sync_api import sync_playwright
FP='4722F09F4941067B93B273A8A03F6DAEE162C200'
q=sys.argv[1]; out=sys.argv[2]
cookie=open('/tmp/tor_cookie','rb').read()
def ctl(cmd):
    s=socket.create_connection(('127.0.0.1',9051),timeout=10)
    s.sendall(b'AUTHENTICATE '+binascii.hexlify(cookie)+b'\r\n'); time.sleep(0.2); s.recv(200)
    s.sendall(cmd.encode()+b'\r\n'); time.sleep(0.3); r=s.recv(200); s.close(); return r
ctl(f'SETCONF ExitNodes={FP} StrictNodes=1'); ctl('SIGNAL NEWNYM'); time.sleep(4)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':950},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'socks5://127.0.0.1:9050'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/search?q=weather&hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(3)
    if 'unusual traffic' in pg.inner_text('body').lower(): print("warmup captcha"); sys.exit(1)
    pg.goto('https://www.google.com/search?tbm=isch&q='+q.replace(' ','+')+'&hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(6)
    t=pg.inner_text('body')
    print("captcha:", 'unusual traffic' in t.lower(), "len", len(t))
    pg.screenshot(path=out)
    b.close()
