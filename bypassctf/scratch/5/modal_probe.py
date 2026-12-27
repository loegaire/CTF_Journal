import asyncio, json
from playwright.async_api import async_playwright

async def main():
    cookies=json.load(open('/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled","--ignore-certificate-errors","--autoplay-policy=no-user-gesture-required"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36', ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.add_cookies(cookies)
        page=await ctx.new_page()
        reqs=[]
        page.on('request', lambda r: reqs.append(r.url) if 'bypassctf' in r.url else None)
        await page.goto('https://bypassctf.isdf.tech/challenges', wait_until='domcontentloaded'); await page.wait_for_selector('.challenge-button', timeout=20000)
        await page.wait_for_timeout(2500)
        # find challenge 5 button
        btns=await page.query_selector_all('.challenge-button')
        print('buttons',len(btns)); print('texts sample', [await x.inner_text() for x in btns[:8]])
        target=None
        for btn in btns:
            t=await btn.inner_text()
            if 'RESIDUAL SIGNAL' in t.upper():
                target=btn; break
        print('found', bool(target));
        if not target:
            print([await x.inner_text() for x in btns][:80]); await b.close(); return
        await target.click()
        await page.wait_for_selector('#challenge-window.show', timeout=15000)
        await page.wait_for_timeout(1500)
        info=await page.evaluate("""() => {
          const w=document.querySelector('#challenge-window');
          const out={};
          const walk=(el,depth)=>{ if(!el) return null; const cs=getComputedStyle(el); return {tag:el.tagName, cls:el.className, id:el.id, sh:el.scrollHeight, ch:el.clientHeight, sw:el.scrollWidth, cw:el.clientWidth, oy:cs.overflowY, ox:cs.overflowX, pos:cs.position, text:(el.innerText||'').slice(0,80)} };
          const chain=[]; let el=w.querySelector('.challenge-desc, .modal-body, .modal-content, .modal-dialog');
          out.modal=walk(w.querySelector('.modal-content'));
          out.body=walk(w.querySelector('.modal-body'));
          out.dialog=walk(w.querySelector('.modal-dialog'));
          out.win=walk(w); out.docSh=document.documentElement.scrollHeight; out.docCh=document.documentElement.clientHeight;
          out.html=w.querySelector('.challenge-desc')?.outerHTML;
          out.descRect=w.querySelector('.challenge-desc')?.getBoundingClientRect().toJSON();
          return out;
        }""")
        print(json.dumps(info, indent=1)[:3000])
        # scroll the modal body down
        before=await page.evaluate("document.querySelector('#challenge-window .modal-body').scrollTop")
        await page.mouse.move(640,400)
        await page.mouse.wheel(0, 1200)
        await page.wait_for_timeout(800)
        after=await page.evaluate("document.querySelector('#challenge-window .modal-body').scrollTop")
        print('modal scrollTop', before, '->', after)
        # also scroll document
        sb=await page.evaluate("[scrollY, document.documentElement.scrollHeight, innerHeight]")
        await page.keyboard.press('ArrowDown'); await page.mouse.wheel(0,2000)
        await page.wait_for_timeout(500)
        sa=await page.evaluate("[scrollY, document.documentElement.scrollHeight, innerHeight]")
        print('doc scroll', sb, '->', sa)
        # dump any elements with scrollHeight>clientHeight inside window
        arr=await page.evaluate("""() => [...document.querySelectorAll('#challenge-window *')].filter(e=>e.scrollHeight>e.clientHeight+2 && getComputedStyle(e).overflowY!=='visible').map(e=>({tag:e.tagName,cls:e.className,sh:e.scrollHeight,ch:e.clientHeight,oy:getComputedStyle(e).overflowY,text:(e.innerText||'').slice(0,100)}))""")
        print('scrollables:', json.dumps(arr)[:1500])
        # unique new requests
        print('nreq',len(reqs)); print('\n'.join(reqs[-25:]))
        await b.close()
asyncio.run(main())
