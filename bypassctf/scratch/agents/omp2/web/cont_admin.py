import base64, hashlib, hmac, json, time, urllib.request, urllib.error
B = "http://20.207.193.56:8796"
ADMIN_TOK = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCIsImtpZCI6ImRlZmF1bHQifQ.eyJlbWFpbCI6ImFnZW50NzJAZXhhbXBsZS5jb20iLCJyb2xlIjoiYWRtaW4iLCJleHAiOjE3OTgzMTI1MzQsImFkbV9zaWciOiIzMTRjYjI0ZDg0ODcxMzYzODY1YWY2MjMyYTFlZjNjNDEyMjAwOTU5MDVjY2FkMjU2ZTM4YjM2MTQwMTAyOTg5In0.wzzJNcM5L8hk-hJlls8gRr4G-8FZyhkUi3DIB9HGpKY"
def get(path):
    req = urllib.request.Request(B + path, headers={"Cookie": f"ct_session={ADMIN_TOK}"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r: return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e: return e.code, e.read().decode(errors="replace")
    except Exception as e: return -1, str(e)[:100]
