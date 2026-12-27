import time, urllib.parse
from playwright.sync_api import sync_playwright
tests=[
 ('bing_plain','https://www.bing.com/search?q=cuttack'),
 ('tineye','https://tineye.com/search?url='+urllib.parse.quote(open('yurl.txt').read().strip(),safe='')),
 ('tineye_home','https://tineye.com/'),
 ('baidu','https://graph.baidu.com/'),
 ('yandex2','https://yandex.com/images/search?rpt=imageview&url='+urllib.parse.quote(open('yurl.txt').read().strip(),safe='')),
]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    for name,u in tests:
        pg=ctx.new_page()
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000); time.sleep(7)
            t=pg.inner_text('body')
            print("====",name,"URL:",pg.url[:150]); print("TITLE:",pg.title()[:90],"| len:",len(t),"| challenge:", ('One last step' in t or 'unusual traffic' in t))
            print(t[:300].replace('\n',' | '))
            open(f'wm_{name}.txt','w').write(t)
            pg.screenshot(path=f'wm_{name}.png')
        except Exception as e: print("ERR",name,repr(e)[:150])
        pg.close()
    b.close()
