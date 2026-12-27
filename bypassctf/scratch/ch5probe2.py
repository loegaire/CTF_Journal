import asyncio, sys
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from probe_boot import probe_boot, cf_wait
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await probe_boot(p)
        await cf_wait(page, "https://bypassctf.isdf.tech/challenges")
        await asyncio.sleep(4)
        # expand the Miscellaneous category
        await page.evaluate("""() => {
          const heads = [...document.querySelectorAll('h1,h2,h3,h4,h5,button,a,div.category-header,span')];
          const h = heads.find(e => (e.innerText || '').trim().toUpperCase() === 'MISCELLANEOUS');
          if (h) h.click();
        }""")
        await asyncio.sleep(3)
        clicked = await page.evaluate("""() => {
          const cards = [...document.querySelectorAll('a, .challenge-wrapper, .card, .col-12, div[class*=challenge]')];
          const t = cards.find(c => (c.innerText || '').toUpperCase().includes('RESIDUAL'));
          if (t) { t.click(); return 'clicked: ' + t.className; }
          return 'still not found';
        }""")
        print(clicked)
        await asyncio.sleep(3)
        modal = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show .modal-body') || document.querySelector('.challenge-desc');
          return m ? m.innerHTML.slice(0, 2500) : 'no modal';
        }""")
        print("MODAL:", modal[:1200])
        # scroll everything scrollable inside the modal to the bottom
        await page.evaluate("""() => {
          document.querySelectorAll('.modal.show, .modal.show *').forEach(el => { try { if (el.scrollHeight > el.clientHeight) el.scrollTop = el.scrollHeight; } catch (e) {} });
          window.scrollTo(0, document.body.scrollHeight);
        }""")
        await asyncio.sleep(2)
        txt = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show');
          return m ? m.innerText : '';
        }""")
        print("MODAL TEXT after scroll:", txt[:900])
        # any elements with scroll heights larger than client (hidden content)
        scrollables = await page.evaluate("""() => {
          const out = [];
          document.querySelectorAll('.modal.show *').forEach(el => {
            if (el.scrollHeight > el.clientHeight + 4) out.push({cls: (el.className||'').toString().slice(0,50), sh: el.scrollHeight, ch: el.clientHeight});
          });
          return out;
        }""")
        print("SCROLLABLES:", scrollables[:10])
        await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/ch5_modal.png", full_page=True)
        await browser.close()

asyncio.run(main())
