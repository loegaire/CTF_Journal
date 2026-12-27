import sys, base64, json, urllib.request

def describe(path, prompt="Read all text in this image verbatim. Then describe what the image shows, including any signs, landmarks, buildings, places, or clues you can see. Be specific."):
    b64 = base64.b64encode(open(path,'rb').read()).decode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
        data=json.dumps({"model":"qwen2.5vl:3b","prompt":prompt,"images":[b64],"stream":False, "options":{"temperature":0.2}}).encode(),
        headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read()).get("response","")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print("=====", p)
        print(describe(p))
