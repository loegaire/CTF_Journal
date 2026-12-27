import json, sys, time, urllib.parse
import requests

BASE = "https://16.178.198.97:8443"
COOKIE = "__Host-play-sanity=b9d044912f1106274972eb38080f6ce287f0636b6fa9d3af85b969453e102c7d"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"

HEADERS = {
    "Cookie": COOKIE,
    "Origin": BASE,
    "Referer": BASE + "/sanity/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "sec-ch-ua": '"Chromium";v="152", "Not?A_Brand";v="24", "Google Chrome";v="152"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"',
    "User-Agent": UA,
}

S = requests.Session()
S.headers.update(HEADERS)
S.verify = False
import urllib3
urllib3.disable_warnings()

def call(method, path, body=None, timeout=30):
    url = BASE + path
    r = S.request(method, url, json=body, timeout=timeout)
    try:
        data = r.json()
    except Exception:
        data = r.text[:1000]
    return r.status_code, data

def post(path, body=None, timeout=30):
    return call("POST", path, body if body is not None else {}, timeout)

if __name__ == "__main__":
    print(post("/sanity/api/session"))
