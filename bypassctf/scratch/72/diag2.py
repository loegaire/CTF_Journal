import json,time,sys
sys.path.insert(0,'.')
from probe_client import probe, token
OP=token("operator")
def call(body, cookie=OP):
    import urllib.request, urllib.error
    B="http://20.207.193.56:8796"
    req=urllib.request.Request(B+"/api/probe", data=json.dumps(body).encode(), headers={"Content-Type":"application/json","Cookie":"ct_session="+cookie})
    try:
        with urllib.request.urlopen(req,timeout=20) as r: return r.status,r.read().decode(errors="replace")
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors="replace")
    except Exception as e: return -1,str(e)
tests=[
 ("empty",{}),
 ("missing",{"x":1}),
 ("url int",{"url":123}),
 ("url null",{"url":None}),
 ("url list",{"url":["http://orchestrator:9000/health"]}),
 ("url dict",{"url":{"a":1}}),
 ("url empty",{"url":""}),
 ("not a url",{"url":"not a url"}),
 ("http://",{"url":"http://"}),
 ("http://x",{"url":"http://x"}),
 ("orchestrator no scheme",{"url":"orchestrator:9000/health"}),
 ("userinfo",{"url":"http://user:pass@orchestrator:9000/health"}),
 ("backslash",{"url":"http://orchestrator:9000\\@127.0.0.1:9000/health"}),
 ("newline",{"url":"http://orchestrator:9000/health%0d%0aX-Test:1"}),
 ("at",{"url":"http://orchestrator:9000@127.0.0.1:9000/health"}),
 ("scheme uppercase",{"url":"HTTP://orchestrator:9000/health"}),
 ("https orch",{"url":"https://orchestrator:9000/health"}),
 ("double slash",{"url":"http://orchestrator:9000//config"}),
 ("dot path",{"url":"http://orchestrator:9000/./config"}),
 ("case path",{"url":"http://orchestrator:9000/CONFIG"}),
 ("trailing slash",{"url":"http://orchestrator:9000/config/"}),
]
for name,body in tests:
    st,b=call(body)
    print(f"### {name}: {st} {b[:400].replace(chr(10),' ')}")
    time.sleep(0.45)
