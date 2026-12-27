import asyncio, sys
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from probe_boot import probe_boot, cf_wait
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await probe_boot(p)
        await cf_wait(page, "https://bypassctf.isdf.tech/challenges")
        await asyncio.sleep(4)
        n = await page.evaluate("""async () => {
          const cards = [...document.querySelectorAll('a, .challenge-wrapper, .card, .col-12')];
          const t = cards.find(c => (c.innerText || '').toUpperCase().includes('RESIDUAL'));
          if (t) { t.click(); return 'clicked: ' + t.className; }
          const names = [...document.querySelectorAll('.challenge-name, .card-title, h3, h4')].map(e => e.innerText.trim());
          return 'not found; names: ' + names.slice(0, 30).join(', ');
        }""")
        print(n)
        await asyncio.sleep(3)
        modal = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show .modal-body') || document.querySelector('.challenge-desc');
          return m ? m.innerHTML.slice(0, 2500) : 'no modal';
        }""")
        print("MODAL:", modal[:1200])
        await page.evaluate("""() => {
          document.querySelectorAll('.modal.show *, .challenge-desc').forEach(el => { try { el.scrollTop = el.scrollHeight; } catch (e) {} });
        }""")
        await asyncio.sleep(2)
        txt = await page.evaluate("""() => {
          const m = document.querySelector('.modal.show');
          return m ? m.innerText : '';
        }""")
        print("MODAL TEXT after scroll:", txt[:800])
        await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/ch5_modal.png", full_page=True)
        await browser.close()

asyncio.run(main())
