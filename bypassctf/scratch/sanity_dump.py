import asyncio, json
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
sys_paths = "/home/thinh/ctf/bypassctf/scratch"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 1366, "height": 2000}, locale="en-US",
            user_agent=UA, ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        ck = []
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
        # full DOM info
        info = await page.evaluate("""() => {
          const out = {url: location.href, text: document.body.innerText, imgs: [], buttons: [], inputs: []};
          for (const im of document.querySelectorAll('img')) out.imgs.push({src: im.src, cls: im.className, w: im.naturalWidth, h: im.naturalHeight});
          for (const b of document.querySelectorAll('button')) out.buttons.push({t: (b.innerText||'').trim(), cls: b.className, disabled: b.disabled});
          for (const i of document.querySelectorAll('input,textarea,select')) out.inputs.push({tag: i.tagName, id: i.id, cls: i.className, type: i.type||'', ph: i.placeholder||''});
          out.rules = [...document.querySelectorAll('.rule-card')].map(c => ({
            text: c.innerText.replace(/\\n+/g, ' | '),
            imgs: [...c.querySelectorAll('img')].map(i => ({src: i.src, cls: i.className}))
          }));
          return out;
        }""")
        print(json.dumps(info, indent=1)[:6000])
        await page.screenshot(path=sys_paths + "/sanity_screen.png", full_page=True)
        # download each rule image
        import base64
        imgs = await page.evaluate("""async () => {
          const out = [];
          for (const im of document.querySelectorAll('img')) {
            try { const r = await fetch(im.src); const b = await r.blob();
              const data = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(b); });
              out.push({src: im.src.slice(0, 120), cls: im.className, data});
            } catch (e) { out.push({src: im.src.slice(0, 120), cls: im.className, err: String(e)}); }
          }
          return out;
        }""")
        import os
        os.makedirs(sys_paths + "/s3imgs", exist_ok=True)
        meta = []
        for i, im in enumerate(imgs):
            if im.get("data") and im["data"].startswith("data:"):
                hdr, b64 = im["data"].split(",", 1)
                ext = "png" if "png" in hdr else "jpg"
                fn = f"{sys_paths}/s3imgs/img{i:02d}_{im['cls'].replace(' ', '_')[:40]}.{ext}"
                open(fn, "wb").write(base64.b64decode(b64))
                meta.append({"i": i, "file": fn, "cls": im["cls"], "src": im["src"]})
        json.dump(meta, open(sys_paths + "/s3imgs/index.json", "w"), indent=1)
        print("saved imgs:", len(meta))
        await browser.close()

asyncio.run(main())
