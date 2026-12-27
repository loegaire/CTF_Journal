import time, urllib.parse
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
urls=[
 'https://www.google.com/searchbyimage?image_url='+urllib.parse.quote(yurl,safe='')+'&hl=en',
 'https://www.google.com/searchbyimage?image_url='+urllib.parse.quote(yurl,safe='')+'&client=firefox-b-d&hl=en',
 'https://images.google.com/searchbyimage?image_url='+urllib.parse.quote(yurl,safe='')+'&hl=en',
]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    for i,u in enumerate(urls):
        pg=ctx.new_page()
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000); time.sleep(8)
            t=pg.inner_text('body')
            print("====",i,"URL:",pg.url[:250]); print("TITLE:",pg.title()[:100]); print("captcha:", 'unusual traffic' in t, "len:",len(t))
            print(t[:400].replace('\n',' | '))
            open(f'sbi_legacy_{i}.txt','w').write(t); open(f'sbi_legacy_{i}.html','w').write(pg.content())
            pg.screenshot(path=f'sbi_legacy_{i}.png')
        except Exception as e: print("ERR",repr(e)[:150])
        pg.close()
    b.close()
