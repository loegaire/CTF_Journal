import asyncio, json, base64, os
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
SP = "/home/thinh/ctf/bypassctf/scratch"

TEXT = sys_text = "sanity-test-123"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 1366, "height": 2200}, locale="en-US",
            user_agent=UA, ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        ck = []
        for c in json.load(open(f"{SP}/../dumps/session_cookies_auth.json".replace("scratch/../", ""))) if False else []:
            pass
        for c in json.load(open("/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json")):
            if c.get("name") == "session":
                ck.append({"name": "session", "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"), "httpOnly": True})
        for c in open("/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt").read().strip().split("; "):
            if c.startswith("cf_clearance="):
                ck.append({"name": "cf_clearance", "value": c.split("=", 1)[1], "domain": ".isdf.tech", "path": "/"})
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/play/sanity", wait_until="domcontentloaded", timeout=90000)
        for i in range(30):
            await asyncio.sleep(1.5)
            if "16.178.198.97" in page.url and "moment" not in (await page.title()).lower():
                break
        await page.wait_for_load_state("domcontentloaded")
        await asyncio.sleep(3)
        ta = page.locator("#entry")
        await ta.click()
        await ta.type(TEXT, delay=60)
        await asyncio.sleep(4)
        info = await page.evaluate("""() => ({
          text: document.body.innerText,
          value: document.querySelector('#entry')?.value,
          rules: [...document.querySelectorAll('.rule-card')].map(c => ({
            text: c.innerText.replace(/\\n+/g, ' | '),
            imgs: [...c.querySelectorAll('img')].map(i => ({src: i.src, cls: i.className}))
          })),
          buttons: [...document.querySelectorAll('button')].map(b => ({t:(b.innerText||'').trim(), cls:b.className, disabled:b.disabled})),
          imgs: [...document.querySelectorAll('img')].map(i => i.src)
        })""")
        print(json.dumps(info, indent=1)[:8000])
        await page.screenshot(path=f"{SP}/sanity_typed.png", full_page=True)
        imgs = await page.evaluate("""async () => {
          const out = [];
          for (const im of document.querySelectorAll('img')) {
            try { const r = await fetch(im.src); const b = await r.blob();
              const data = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(b); });
              out.push({src: im.src, cls: im.className, data});
            } catch (e) {}
          }
          return out;
        }""")
        os.makedirs(f"{SP}/s3imgs", exist_ok=True)
        meta = []
        for i, im in enumerate(imgs):
            if im.get("data", "").startswith("data:"):
                hdr, b64 = im["data"].split(",", 1)
                ext = "png" if "png" in hdr else "jpg"
                fn = f"{SP}/s3imgs/t{i:02d}_{im['cls'].replace(' ', '_')[:40]}.{ext}"
                open(fn, "wb").write(base64.b64decode(b64))
                meta.append({"i": i, "file": fn, "cls": im["cls"], "src": im["src"][:150]})
        json.dump(meta, open(f"{SP}/s3imgs/index_typed.json", "w"), indent=1)
        print("IMGS:", json.dumps(meta, indent=1)[:3000])
        await browser.close()

asyncio.run(main())
