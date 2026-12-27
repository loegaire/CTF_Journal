import asyncio, sys, json
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from probe_boot import probe_boot, cf_wait
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await probe_boot(p)
        await cf_wait(page, "https://bypassctf.isdf.tech/challenges")
        await asyncio.sleep(4)
        # open ch5 modal
        await page.evaluate("""() => {
          const els = [...document.querySelectorAll('*')].filter(e => (e.childElementCount === 0) && (e.innerText || '').trim().toUpperCase() === 'RESIDUAL SIGNAL');
          if (els.length) { let cur = els[0]; for (let k=0;k<6 && cur;k++){ if (cur.tagName==='BUTTON'||cur.tagName==='A'){cur.click();break;} cur=cur.parentElement; } }
        }""")
        await asyncio.sleep(2)
        # 1. search entire DOM outerHTML for flag
        html = await page.evaluate("document.documentElement.outerHTML")
        print("flag in DOM:", [x for x in __import__('re').findall(r"BYPASS[_A-Za-z0-9{}]*", html)][:5])
        # 2. wheel events inside modal
        before = await page.evaluate("document.body.innerText.length")
        for i in range(6):
            await page.mouse.move(700, 400)
            await page.mouse.wheel(0, 600)
            await asyncio.sleep(0.3)
        after = await page.evaluate("document.body.innerText.length")
        print("text len before/after wheel:", before, after)
        # 3. check for scroll listeners / hidden elements in modal
        modal_info = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show');
          if (!m) return 'no modal';
          const out = {cls: m.className, html: m.innerHTML.length, hidden: []};
          m.querySelectorAll('*').forEach(e => {
            const cs = getComputedStyle(e);
            if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') out.hidden.push({tag: e.tagName, cls: (e.className||'').toString().slice(0,40)});
          });
          return out;
        }""")
        print("modal info:", json.dumps(modal_info)[:600])
        # 4. fetch feedback js
        for path in ["/event-2612/feedback-v2.js"]:
            src = await page.evaluate("(u) => fetch(u).then(r => r.text()).catch(e => 'ERR ' + e)", path)
            print("="*8, path, len(src)); print(src[:3000])
        await browser.close()

asyncio.run(main())
