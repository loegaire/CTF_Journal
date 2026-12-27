import asyncio, json, re, sys, random
sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch")
from sanity_step import boot
from playwright.async_api import async_playwright

def log(*a):
    print(f"[{__import__('time').strftime('%H:%M:%S')}]", *a, flush=True)

async def graphemes(page, s):
    return await page.evaluate("""(s) => {
      const seg = new Intl.Segmenter('en', {granularity: 'grapheme'});
      return [...seg.segment(s)].length;
    }""", s)

async def del_sub(page, ta, sub):
    val = await ta.input_value()
    i = val.find(sub)
    if i < 0:
        return False
    await ta.evaluate(f"el => {{ el.focus(); el.setSelectionRange({i}, {i+len(sub)}); }}")
    await page.keyboard.press("Backspace")
    await asyncio.sleep(1.0)
    return True

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await boot(p)
        ta = page.locator("#entry")
        val = await ta.input_value()
        g = await graphemes(page, val)
        log("value:", repr(val))
        log("pychars", len(val), "graphemes", g)
        # free room: delete safe junk
        for sub in ["sanity-test-", "i love jasuskixd", "🐛", "🏋️‍♂️", "💩"]:
            while sub in val:
                ok = await del_sub(page, ta, sub)
                if not ok:
                    break
                val = await ta.input_value()
                log("deleted", repr(sub), "-> g", await graphemes(page, val))
        log("after cleanup:", repr(val), "g", await graphemes(page, val))
        # try shortest timestamp URL forms
        for cand in ["xvFZjo5P9G0&t=4s", "youtu.be/xvFZjo5P9G0?t=4s", "https://youtu.be/xvFZjo5P9G0?t=4s",
                     "youtube.com/watch?v=xvFZjo5P9G0&t=4s", "https://www.youtube.com/watch?v=xvFZjo5P9G0&t=4s"]:
            cur = await ta.input_value()
            cg = await graphemes(page, cur)
            need = await graphemes(page, cand)
            if cg + need > 131:
                log("skip (no room):", cand, cg, need)
                continue
            await ta.click()
            await ta.press("End")
            await ta.type(cand, delay=random_delay())
            await asyncio.sleep(6)
            nv = await ta.input_value()
            st = await page.evaluate("""() => [...document.querySelectorAll('.rule-card')].map(c => ({
              id: c.querySelector('.rule-number')?.innerText, passed: c.className.includes('passed')}))""")
            failing = [r["id"] for r in st if not r["passed"]]
            log("tried", cand, "failing:", failing)
            if not failing:
                log("ALL PASSED!")
                break
            # remove candidate before next try
            if cand in nv:
                await del_sub(page, ta, cand)
        await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/s3fix24_end.png", full_page=True)
        await browser.close()

def random_delay():
    import random
    return 180

asyncio.run(main())
