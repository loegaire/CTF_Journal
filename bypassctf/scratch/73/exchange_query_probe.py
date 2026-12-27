#!/usr/bin/env python3
"""Probe /api/token/exchange via query string params and additional token headers."""
import sys, json, time, urllib.request, urllib.error, urllib.parse
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def post(path, obj, headers=None):
    h = {"content-type": "application/json", "user-agent": gw.UA}
    if headers: h.update(headers)
    r = urllib.request.Request(gw.BASE + path, data=json.dumps(obj).encode(), method="POST", headers=h)
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()

def main():
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    print("tok ok", flush=True)
    time.sleep(0.8)

    qs = ["scope=operator", "role=operator", "type=operator", "typ=operator", "channel=oa",
          "access=oa", "level=oa", "as=operator", "to=operator", "audience=operator",
          "grant=operator", "target=operator", "requested_role=operator"]
    for q in qs:
        st, hd, b = post("/api/token/exchange?" + q, {"guest_token": tok})
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            print("DIFF Q", q, "=>", st, b[:300], flush=True)
        else:
            print("same", q, flush=True)
        time.sleep(0.8)

    # token itself in query
    for q in ["guest_token=" + urllib.parse.quote(tok), "token=" + urllib.parse.quote(tok),
              "access_token=" + urllib.parse.quote(tok),
              "guest_token=" + urllib.parse.quote(tok) + "&scope=operator",
              "guest_token=" + urllib.parse.quote(tok) + "&role=operator"]:
        st, hd, b = post("/api/token/exchange?" + q, {})
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            print("DIFF QTOK", q[:60], "=>", st, b[:300], flush=True)
        else:
            print("same q", q[:60], flush=True)
        time.sleep(0.8)

    # additional headers
    hdrs = [("X-Api-Key", tok), ("X-Access-Key", tok), ("X-Key", tok), ("X-Secret", tok),
            ("X-Exchange-Token", tok), ("X-Operator-Key", tok), ("X-Operator-Access", tok),
            ("X-Operator", tok), ("X-Auth", tok), ("X-Token-Exchange", tok),
            ("X-Requested-Role", "operator"), ("X-Requested-Scope", "operator"),
            ("X-Scope", "operator"), ("X-Transport", "gw/v2")]
    for hn, hv in hdrs:
        st, hd, b = post("/api/token/exchange", {"guest_token": tok}, {hn: hv})
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            print("DIFF HDR", hn, "=>", st, b[:300], flush=True)
        else:
            print("same hdr", hn, flush=True)
        time.sleep(0.8)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
