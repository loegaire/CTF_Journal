import sys, base64, json, urllib.request

def ask(model, path, prompt, n=512):
    b64 = base64.b64encode(open(path,'rb').read()).decode()
    body = json.dumps({"model": model, "prompt": prompt, "images": [b64], "stream": False,
                       "options": {"temperature": 0.2, "num_predict": n}}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body, headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            j = json.loads(r.read())
            return j.get("response","") + "\n[done_reason=%s]" % j.get("done_reason")
    except Exception as e:
        try: detail=e.read().decode()[:300]
        except Exception: detail=""
        return f"ERROR {e} {detail}"

if __name__ == "__main__":
    model=sys.argv[1]; prompt=sys.argv[2]
    for p in sys.argv[3:]:
        print("=====", p)
        print(ask(model, p, prompt))
