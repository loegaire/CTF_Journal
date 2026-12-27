import time
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://images.google.com/?hl=en', wait_until='domcontentloaded', timeout=60000)
    time.sleep(3)
    cam=pg.query_selector('div[aria-label*="image" i], button[aria-label*="image" i]')
    if cam: cam.click(); time.sleep(2)
    # dump visible interactive elements
    els=pg.evaluate('''() => Array.from(document.querySelectorAll('input,textarea,[contenteditable=true],[role=textbox],[role=combobox],button')).map((e,i)=>({i,tag:e.tagName,type:e.type||'',ph:e.getAttribute('placeholder')||e.getAttribute('aria-label')||'',ce:e.getAttribute('contenteditable'),vis:!!(e.offsetWidth||e.offsetHeight),cls:(e.className||'').toString().slice(0,60)}))''')
    for e in els:
        if e['vis'] or e['ce']=='true' or e['tag'] in ('INPUT','TEXTAREA'):
            print(e)
    # try get_by_placeholder regex
    try:
        inp=pg.get_by_placeholder('Dán đường liên kết')
        print("placeholder count:", inp.count())
        if inp.count():
            inp.first.click(); inp.first.fill(yurl); time.sleep(1)
            pg.keyboard.press('Enter'); time.sleep(8)
    except Exception as e:
        print('placeholder err', repr(e)[:200])
        # fallback: contenteditable visible
        ce=pg.query_selector('[contenteditable=true]')
        if ce:
            ce.click(); pg.keyboard.type(yurl); time.sleep(1); pg.keyboard.press('Enter'); time.sleep(8)
    print("URL:", pg.url[:300])
    print("TITLE:", pg.title()[:120])
    txt=pg.inner_text('body'); open('lens3_page.txt','w').write(txt)
    print("TEXT len",len(txt)); print(txt[:2000])
    pg.screenshot(path='lens3_page.png')
    b.close()
