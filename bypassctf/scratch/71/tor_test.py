import time,re
from playwright.sync_api import sync_playwright
loc=open('warp_lens_url.txt').read().strip()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'socks5://127.0.0.1:9050'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    for name,u in [('plain','https://www.google.com/search?q=cuttack&hl=en'), ('lens',loc)]:
        pg=ctx.new_page()
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=90000); time.sleep(7)
            t=pg.inner_text('body'); cap='unusual traffic' in t
            m=re.search(r'IP address: ([0-9a-f:.]+)', t)
            print("====",name,"| url:",pg.url[:90],"| title:",pg.title()[:60],"| captcha:",cap,"| ip:",m.group(1) if m else '-')
            print("   ",t[:300].replace('\n',' | '))
            open(f'tor_{name}.txt','w').write(t); open(f'tor_{name}.html','w').write(pg.content()); pg.screenshot(path=f'tor_{name}.png')
        except Exception as e: print("ERR",name,repr(e)[:150])
        pg.close()
    b.close()
