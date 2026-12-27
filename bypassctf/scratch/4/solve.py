#!/usr/bin/env python3
"""Dead Air II (bypassctf #4) API driver."""
import json, os, sys, time, re
import requests

HOST = "https://16.178.198.97:8444"
COOKIE = "__Host-play-dead-air=bfae88cad62a1350e5369df2400c5d6750fa9dd11599801f2c2d8c6808c67fda"
DIR = os.path.dirname(os.path.abspath(__file__))

HEADERS = {
    "Content-Type": "application/json",
    "Cookie": COOKIE,
    "Origin": HOST,
    "Referer": HOST + "/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    'sec-ch-ua': '"Chromium";v="152", "Not?A_Brand";v="24", "Google Chrome";v="152"',
    "sec-ch-ua-mobile": "?0",
    'sec-ch-ua-platform': '"Linux"',
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36",
}


def api(path, body=None, accept=None, timeout=15):
    h = dict(HEADERS)
    if accept:
        h["Accept"] = accept
    r = requests.post(HOST + "/api/" + path, headers=h, json=body or {}, timeout=timeout, verify=False)
    return r


def save(name, obj):
    p = os.path.join(DIR, name)
    with open(p, "w") as f:
        json.dump(obj, f, indent=1)
    return p


def load(name):
    with open(os.path.join(DIR, name)) as f:
        return json.load(f)


def show_state(st, full=False):
    if st is None:
        print("state: null")
        return
    print(f"id={st.get('id')} stage={st.get('stage')} round={st.get('round')} route={st.get('route')} rev={st.get('rev')} charge={st.get('charge')} noise={st.get('noise')} wrong={st.get('wrong')}")
    print("marks:", json.dumps(st.get("marks"), ensure_ascii=False))
    if full:
        print(json.dumps(st, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "open"
    if cmd == "open":
        r = api("open")
        print(r.status_code, r.text[:5000])
        if r.ok:
            d = r.json()
            if d.get("state"):
                save("state_open.json", d["state"])
                show_state(d["state"])
    elif cmd == "launch":
        r = api("launch")
        print(r.status_code, r.text[:8000])
        if r.ok:
            d = r.json()
            if d.get("state"):
                save("state_launch.json", d["state"])
                show_state(d["state"], full=True)
    elif cmd == "move":
        app = int(sys.argv[2]); action = sys.argv[3]; value = sys.argv[4] if len(sys.argv) > 4 else ""
        st = load("state_latest.json") if os.path.exists(os.path.join(DIR, "state_latest.json")) else {}
        rev = st.get("rev")
        r = api("move", {"app": app, "action": action, "value": value, "rev": rev})
        print(r.status_code, r.text[:5000])
        if r.ok:
            d = r.json()
            if d.get("state"):
                save("state_latest.json", d["state"])
                show_state(d["state"])
    elif cmd == "dump":
        r = api("open")
        print(r.status_code, r.text[:2000])
