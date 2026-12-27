import subprocess, json, urllib.parse, os
UA = "BypassCTFResearch/1.0"
def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    r = subprocess.run(["curl", "-sS", "--max-time", "30", "-A", UA, url], capture_output=True, text=True)
    return json.loads(r.stdout)

titles = [
 "File:Head of a Guardian (Brooklyn Museum 86.21) - 01.jpg",
 "File:Head of a Guardian (Brooklyn Museum 86.21) - 02.jpg",
 "File:Head of a Guardian 13thcentury Japan.jpg",
 "File:Head of a Guardian (Brooklyn Museum 86.21 PS9).jpg",
]
d = api({"action": "query", "titles": "|".join(titles), "prop": "imageinfo", "iiprop": "user|timestamp|extmetadata|url|size", "format": "json"})
outdir = "/tmp/ch58_commons"
os.makedirs(outdir, exist_ok=True)
for pid, pg in d.get("query", {}).get("pages", {}).items():
    ii = (pg.get("imageinfo") or [{}])[0]
    em = ii.get("extmetadata", {})
    print("==", pg.get("title"))
    print("   user:", ii.get("user"), "| ts:", ii.get("timestamp"), "| size:", ii.get("width"), "x", ii.get("height"))
    for k in ("Artist", "DateTimeOriginal", "Credit", "LicenseShortName", "ImageDescription"):
        if k in em:
            print("   ", k, ":", str(em[k].get("value"))[:300].replace("\n", " "))
    if ii.get("url"):
        fn = os.path.join(outdir, pg["title"].split(":", 1)[1].replace(" ", "_"))
        subprocess.run(["curl", "-sS", "-L", "-A", UA, "-o", fn, ii["url"]])
        print("   saved:", fn, os.path.getsize(fn))
