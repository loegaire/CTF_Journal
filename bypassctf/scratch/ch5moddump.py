import asyncio, sys, json
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from probe_boot import probe_boot, cf_wait
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await probe_boot(p)
        await cf_wait(page, "https://bypassctf.isdf.tech/challenges")
        await asyncio.sleep(4)
        await page.evaluate("""() => {
          const els = [...document.querySelectorAll('*')].filter(e => (e.childElementCount === 0) && (e.innerText || '').trim().toUpperCase() === 'RESIDUAL SIGNAL');
          if (els.length) { let cur = els[0]; for (let k=0;k<6 && cur;k++){ if (cur.tagName==='BUTTON'||cur.tagName==='A'){cur.click();break;} cur=cur.parentElement; } }
        }""")
        await asyncio.sleep(3)
        html = await page.evaluate("""() => { const m = document.querySelector('.modal.show'); return m ? m.outerHTML : 'no modal'; }""")
        print(html)
        await browser.close()

asyncio.run(main())
