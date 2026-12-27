import time, re
from playwright.sync_api import sync_playwright
vs=open('lens_variants.txt').read().strip().split('\n')
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    for i,u in enumerate(vs):
        ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            proxy={'server':'http://127.0.0.1:40000'})
        pg=ctx.new_page()
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000); time.sleep(6)
            t=pg.inner_text('body')
            cap='unusual traffic' in t
            print(f"variant {i}: url={pg.url[:90]} | title={pg.title()[:60]} | captcha={cap} | len={len(t)}")
            if not cap:
                print("   ", t[:400].replace('\n',' | '))
                open(f'lens_variant_{i}.txt','w').write(t); open(f'lens_variant_{i}.html','w').write(pg.content())
                pg.screenshot(path=f'lens_variant_{i}.png')
        except Exception as e: print("variant",i,"ERR",repr(e)[:100])
        ctx.close()
    b.close()
