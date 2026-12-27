import time,re
from playwright.sync_api import sync_playwright
loc=open('warp_lens_url.txt').read().strip()
variants={
 'google.com': loc,
 'google.co.in': loc.replace('www.google.com','www.google.co.in'),
 'google.co.in+gl=in': loc.replace('www.google.com','www.google.co.in')+'&gl=in',
 'google.com+gl=in': loc+'&gl=in',
}
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    for name,u in variants.items():
        ctx=b.new_context(locale='en-IN', viewport={'width':1400,'height':900},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            proxy={'server':'http://127.0.0.1:40000'})
        pg=ctx.new_page()
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000); time.sleep(6)
            t=pg.inner_text('body')
            cap='unusual traffic' in t
            m=re.search(r'IP address: ([0-9a-f:.]+)', t)
            print(name,"| url:",pg.url[:80],"| title:",pg.title()[:60],"| captcha:",cap,"| ip:",m.group(1) if m else '-')
            if not cap:
                open(f'warp_lens_{name}.txt','w').write(t); open(f'warp_lens_{name}.html','w').write(pg.content())
                print("   TEXT:",t[:600].replace('\n',' | '))
                pg.screenshot(path=f'warp_lens_{name}.png')
        except Exception as e:
            print(name,"ERR",repr(e)[:120])
        ctx.close()
    b.close()
