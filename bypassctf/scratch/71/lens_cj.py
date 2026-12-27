import time, re, sys
from playwright.sync_api import sync_playwright

loc=open('lens_url.txt').read().strip()
cookies=[]
for line in open('cj.txt'):
    if line.startswith('#') or not line.strip(): continue
    parts=line.strip().split('\t')
    if len(parts)==7:
        dom,flag,path,secure,exp,name,val=parts
        cookies.append({'name':name,'value':val,'domain':dom,'path':path,'secure':secure=='TRUE','expires':int(exp) if exp.isdigit() else -1})

with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    ctx.add_cookies(cookies)
    pg=ctx.new_page()
    pg.goto(loc, wait_until='domcontentloaded', timeout=60000)
    time.sleep(8)
    print("URL:", pg.url[:200])
    print("TITLE:", pg.title()[:120])
    txt=pg.inner_text('body')
    open('lens_cj_page.txt','w').write(txt)
    open('lens_cj_page.html','w').write(pg.content())
    print("TEXT len", len(txt))
    print(txt[:2000])
    pg.screenshot(path='lens_cj_page.png', full_page=False)
    b.close()
