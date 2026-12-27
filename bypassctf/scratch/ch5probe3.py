import asyncio, sys
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from probe_boot import probe_boot, cf_wait
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await probe_boot(p)
        await cf_wait(page, "https://bypassctf.isdf.tech/challenges")
        await asyncio.sleep(4)
        info = await page.evaluate("""() => {
          const els = [...document.querySelectorAll('*')].filter(e => (e.childElementCount === 0) && (e.innerText || '').trim().toUpperCase() === 'RESIDUAL SIGNAL');
          if (!els.length) return 'no leaf found';
          const e = els[0];
          let chain = [];
          let cur = e;
          for (let k = 0; k < 5 && cur; k++) { chain.push(cur.tagName + '.' + (cur.className || '').toString().slice(0, 60)); cur = cur.parentElement; }
          return 'leaf found; chain: ' + chain.join(' < ');
        }""")
        print(info)
        # click the clickable ancestor (CTFd cards are <button> or <a>)
        clicked = await page.evaluate("""() => {
          const els = [...document.querySelectorAll('*')].filter(e => (e.childElementCount === 0) && (e.innerText || '').trim().toUpperCase() === 'RESIDUAL SIGNAL');
          if (!els.length) return 'no leaf';
          let cur = els[0];
          for (let k = 0; k < 6 && cur; k++) {
            if (cur.tagName === 'BUTTON' || cur.tagName === 'A' || (cur.getAttribute && cur.getAttribute('onclick'))) { cur.click(); return 'clicked ' + cur.tagName; }
            cur = cur.parentElement;
          }
          els[0].click();
          return 'clicked leaf';
        }""")
        print(clicked)
        await asyncio.sleep(3)
        modal = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show .modal-body') || document.querySelector('.challenge-desc');
          return m ? m.innerHTML.slice(0, 2000) : 'no modal';
        }""")
        print("MODAL:", modal[:1000])
        # scroll all modal scrollables
        await page.evaluate("""() => {
          document.querySelectorAll('.modal.show, .modal.show *').forEach(el => { try { if (el.scrollHeight > el.clientHeight) el.scrollTop = el.scrollHeight; } catch (e) {} });
        }""")
        await asyncio.sleep(2)
        txt = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show');
          return m ? m.innerText : '';
        }""")
        print("AFTER SCROLL:", txt[:700])
        await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/ch5_modal.png", full_page=True)
        await browser.close()

asyncio.run(main())
