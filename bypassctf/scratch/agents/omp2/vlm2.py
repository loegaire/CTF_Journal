import sys, base64, json, urllib.request, time

def ask(path, prompt, model="qwen2.5vl:3b", num_predict=200):
    b64 = base64.b64encode(open(path,'rb').read()).decode()
    body = {"model": model, "prompt": prompt, "images": [b64], "stream": False,
            "options": {"temperature": 0.1, "num_ctx": 2048, "num_predict": num_predict}}
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        out = json.loads(r.read()).get("response", "")
    return out, round(time.time()-t0, 1)

if __name__ == "__main__":
    path = sys.argv[1]; prompt = sys.argv[2]
    model = sys.argv[3] if len(sys.argv) > 3 else "qwen2.5vl:3b"
    out, dt = ask(path, prompt, model)
    print(f"[{dt}s]", out)
