import subprocess, json, urllib.parse
UA = "BypassCTFResearch/1.0 (contact: thinh@example.com)"
def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    r = subprocess.run(["curl", "-sS", "--max-time", "30", "-A", UA, url], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception as e:
        print("ERR", e, r.stdout[:200]); return {}
t = "File:Head of a Guardian (Brooklyn Museum 86.21 PS9).jpg"
d = api({"action": "query", "titles": t, "prop": "categories|imageinfo|captioninfo|revisions", "cllimit": "50", "format": "json",
         "iiprop": "user|timestamp|comment|extmetadata|url", "rvprop": "content", "rvslots": "main"})
for pid, pg in d.get("query", {}).get("pages", {}).items():
    print("TITLE:", pg.get("title"))
    for c in pg.get("categories", []) or []:
        print("  CAT:", c["title"])
    ii = (pg.get("imageinfo") or [{}])[0]
    print("  user:", ii.get("user"), ii.get("timestamp"))
    print("  comment:", ii.get("comment"))
    print("  url:", ii.get("url"))
    em = ii.get("extmetadata", {})
    for k in ("Artist", "ImageDescription", "DateTimeOriginal", "Credit", "LicenseShortName", "Categories"):
        if k in em:
            print("  ", k, ":", str(em[k].get("value"))[:200])
    rev = (pg.get("revisions") or [{}])[0].get("slots", {}).get("main", {}).get("*", "")
    print("  wikitext:", rev[:1500])
