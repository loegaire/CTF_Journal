import subprocess, json, urllib.parse
UA = "BypassCTFResearch/1.0"
def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    r = subprocess.run(["curl", "-sS", "--max-time", "30", "-A", UA, url], capture_output=True, text=True)
    return json.loads(r.stdout)
for cat in ["Category:Buddhist sculptures from Japan in the Brooklyn Museum", "Category:Buddhist sculptures of the Kamakura period"]:
    d = api({"action": "query", "list": "categorymembers", "cmtitle": cat, "cmtype": "file", "cmlimit": "100", "format": "json"})
    mem = d.get("query", {}).get("categorymembers", [])
    print("==", cat, len(mem))
    for m in mem[:60]:
        print("  ", m["title"])
