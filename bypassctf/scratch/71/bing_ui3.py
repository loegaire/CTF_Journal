import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0',
        proxy={'server':'http://127.0.0.1:40000'})
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.bing.com/images', wait_until='domcontentloaded', timeout=60000); time.sleep(4)
    print("URL0:",pg.url[:120],"TITLE:",pg.title()[:60])
    # find camera / visual search button
    cands=pg.query_selector_all('button, [role=button], a')
    cam=None
    for e in cands:
        try:
            al=(e.get_attribute('aria-label') or '')+' '+(e.get_attribute('title') or '')+' '+(e.get_attribute('id') or '')
            if any(k in al.lower() for k in ['camera','visual','image search','search using']):
                if e.is_visible(): cam=e; print("found button:",al[:80]); break
        except Exception: pass
    if cam:
        cam.click(); time.sleep(2)
        pg.screenshot(path='bing_ui3_dialog.png')
        ins=pg.query_selector_all('input[type=file]')
        print("file inputs:",len(ins))
        if ins:
            ins[0].set_input_files('/home/thinh/ctf/bypassctf/scratch/71/wowww.png'); time.sleep(10)
            print("URL1:",pg.url[:300]); print("TITLE1:",pg.title()[:100])
            t=pg.inner_text('body'); open('bing_ui3.txt','w').write(t)
            print("len",len(t),"challenge:", 'One last step' in t); print(t[:600].replace('\n',' | '))
            pg.screenshot(path='bing_ui3_result.png')
    b.close()
