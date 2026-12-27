import time, socket, binascii, subprocess, sys, re, random
from playwright.sync_api import sync_playwright

fps=[l.strip() for l in open('exit_fps.txt') if l.strip()]
MAX=int(sys.argv[1]) if len(sys.argv)>1 else 10
START=int(sys.argv[2]) if len(sys.argv)>2 else 0
fps=fps[START:START+MAX]
yurl=open('yurl.txt').read().strip()
cookie=open('/tmp/tor_cookie','rb').read()

def ctl(cmds):
    s=socket.create_connection(('127.0.0.1',9051),timeout=10)
    s.sendall(b'AUTHENTICATE '+binascii.hexlify(cookie)+b'\r\n'); time.sleep(0.2); s.recv(200)
    outs=[]
    for c in cmds:
        s.sendall(c.encode()+b'\r\n'); time.sleep(0.3); outs.append(s.recv(200))
    s.close(); return outs

def exitip():
    try:
        return subprocess.check_output(['curl','-s','--max-time','20','--socks5-hostname','127.0.0.1:9050','https://api.ipify.org'],timeout=25).decode().strip()
    except Exception as e:
        return 'ERR:'+repr(e)[:60]

results={'ok':False}
for i,fp in enumerate(fps):
    print(f"===== [{i}] exit {fp}", flush=True)
    try:
        r=ctl([f'SETCONF ExitNodes={fp} StrictNodes=1', 'SIGNAL NEWNYM'])
        print("  ctl:", [x.decode('latin1').strip() for x in r])
    except Exception as e:
        print("  ctl ERR", repr(e)[:150]); continue
    time.sleep(4)
    ip=exitip(); print("  exit ip:", ip, flush=True)
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            proxy={'server':'socks5://127.0.0.1:9050'})
        ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=ctx.new_page()
        try:
            pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=90000); time.sleep(3)
            cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
            if not cam:
                print("  no cam; body:", pg.inner_text('body')[:120].replace('\n',' | ')); b.close(); continue
            cam.click(); time.sleep(2)
            inp=pg.query_selector('input.cB9M7')
            if not inp:
                print("  no inp"); b.close(); continue
            inp.click(); inp.fill(yurl); time.sleep(1)
            pg.keyboard.press('Enter')
            time.sleep(14)
            t=pg.inner_text('body'); low=t.lower()
            print("  url:", pg.url[:110], "| title:", pg.title()[:70], "| len:", len(t), flush=True)
            if 'unusual traffic' in low:
                print("  CAPTCHA", flush=True)
            elif 'image not found' in low:
                print("  IMAGE NOT FOUND", flush=True)
            else:
                print("  POSSIBLE RESULTS! head:", t[:500].replace('\n',' | '), flush=True)
                open(f'tor_lens_exit_{i}.txt','w').write(t); open(f'tor_lens_exit_{i}.html','w').write(pg.content())
                pg.screenshot(path=f'tor_lens_exit_{i}.png', full_page=False)
                pg.screenshot(path=f'tor_lens_exit_{i}_full.png', full_page=True)
                results['ok']=True
        except Exception as e:
            print("  ERR", repr(e)[:160], flush=True)
        b.close()
    if results['ok']: break
print("DONE", results)
