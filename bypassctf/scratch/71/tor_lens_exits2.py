import time, socket, binascii, subprocess, sys, re, random, json
from playwright.sync_api import sync_playwright

fps=[l.strip() for l in open('nth_55_116_fps.txt') if l.strip()]
yurl=open('yurl.txt').read().strip()
cookie=open('/tmp/tor_cookie','rb').read()
LOG=open('torloop2.log','a')
def log(*a, **k):
    s=' '.join(str(x) for x in a)
    print(s, flush=True); LOG.write(s+'\n'); LOG.flush()

def ctl(cmd):
    s=socket.create_connection(('127.0.0.1',9051),timeout=10)
    s.sendall(b'AUTHENTICATE '+binascii.hexlify(cookie)+b'\r\n'); time.sleep(0.2); s.recv(200)
    s.sendall(cmd.encode()+b'\r\n'); time.sleep(0.3); r=s.recv(200); s.close(); return r

def exitip():
    try:
        return subprocess.check_output(['curl','-s','--max-time','20','--socks5-hostname','127.0.0.1:9050','https://api.ipify.org'],timeout=25).decode().strip()
    except Exception as e:
        return 'ERR'

results={'ok':False}
for i,fp in enumerate(fps):
    log(f"===== [{i}] exit {fp}", flush=True)
    try:
        r=ctl(f'SETCONF ExitNodes={fp} StrictNodes=1'); r2=ctl('SIGNAL NEWNYM')
        log("  ctl:", r.strip(), r2.strip())
    except Exception as e:
        log("  ctl ERR", repr(e)[:150]); continue
    time.sleep(4)
    ip=exitip(); log("  exit ip:", ip, flush=True)
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            proxy={'server':'socks5://127.0.0.1:9050'})
        ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=ctx.new_page()
        try:
            # warm-up plain search to set cookies
            try:
                pg.goto('https://www.google.com/search?q=weather&hl=en', wait_until='domcontentloaded', timeout=45000); time.sleep(2)
                log("  warmup:", pg.title()[:60], "captcha:", 'unusual traffic' in pg.inner_text('body').lower())
            except Exception as e:
                log("  warmup err", repr(e)[:80])
            pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(2)
            cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
            if not cam:
                log("  no cam"); b.close(); continue
            cam.click(timeout=15000); time.sleep(2)
            inp=pg.query_selector('input.cB9M7')
            if not inp:
                log("  no inp"); b.close(); continue
            inp.click(); inp.fill(yurl); time.sleep(1)
            pg.keyboard.press('Enter')
            time.sleep(12)
            t=pg.inner_text('body'); low=t.lower()
            m=re.search(r'IP address: ([0-9a-f:.]+)', t)
            log("  url:", pg.url[:100], "| title:", pg.title()[:60], "| len:", len(t), "| cip:", m.group(1) if m else '-')
            if 'unusual traffic' in low:
                log("  CAPTCHA")
            elif 'image not found' in low:
                log("  IMAGE NOT FOUND")
            else:
                log("  POSSIBLE RESULTS! head:", t[:600].replace('\n',' | '))
                open(f'tor_lens_exit2_{i}.txt','w').write(t); open(f'tor_lens_exit2_{i}.html','w').write(pg.content())
                pg.screenshot(path=f'tor_lens_exit2_{i}.png', full_page=False)
                pg.screenshot(path=f'tor_lens_exit2_{i}_full.png', full_page=True)
                results['ok']=True
        except Exception as e:
            log("  ERR", repr(e)[:160])
        b.close()
    if results['ok']: break
log("DONE", results)
