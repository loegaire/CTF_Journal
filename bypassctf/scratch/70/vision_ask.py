import base64, json, os, sys, urllib.request

def ask(model, prompt, image_path, api_key_env='NVIDIA_API_KEY', max_tokens=4096):
    key = os.environ[api_key_env]
    b64 = base64.b64encode(open(image_path,'rb').read()).decode()
    body = {
        "model": model,
        "messages": [{"role":"user","content":[
            {"type":"text","text":prompt},
            {"type":"image_url","image_url":{"url":f"data:image/png;base64,{b64}"}}
        ]}],
        "max_tokens": max_tokens,
        "temperature": 0.1,
    }
    req = urllib.request.Request("https://integrate.api.nvidia.com/v1/chat/completions",
        data=json.dumps(body).encode(), headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    return d

if __name__ == '__main__':
    model = sys.argv[1]
    prompt = sys.argv[2]
    path = sys.argv[3]
    d = ask(model, prompt, path)
    try:
        print(d['choices'][0]['message']['content'])
    except Exception:
        print(json.dumps(d)[:2000])
