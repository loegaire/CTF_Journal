import json, subprocess, sys, time, re

BASE = "https://16.178.198.97:8443"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
JAR = "/home/thinh/ctf/bypassctf/scratch/sanity_jar.txt"

def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)

def api(path, body=None):
    cmd = ["curl", "-sk", "-A", UA, "-b", JAR, "-c", JAR, "-X", "POST", BASE + path,
           "-H", "Origin: https://16.178.198.97:8443",
           "-H", "Referer: https://16.178.198.97:8443/sanity/",
           "-w", "\n%{http_code}"]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(body)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    out = r.stdout.rsplit("\n", 1)
    code = int(out[-1].split()[0])
    try:
        return code, json.loads(out[0])
    except Exception:
        return code, out[0][:300]

def rot(i, turns):
    r, c = divmod(i, 3)
    if turns == 0:
        return i
    if turns == 1:  # 90 CW
        return c * 3 + (2 - r)
    if turns == 2:  # 180
        return (2 - r) * 3 + (2 - c)
    if turns == 3:  # 90 CCW
        return (2 - c) * 3 + r
    return i

def cue_answer(turn, arrow):
    if turn == 0:
        return arrow
    if turn == 1:
        return (arrow + 1) % 4
    if turn == 2:
        return (arrow + 2) % 4
    if turn == 3:
        return (arrow + 3) % 4
    return arrow

def main():
    c, d = api("/sanity/api/session")
    if c != 200:
        log("session fail", c, d); return
    sid = d["sessionId"]
    log("sessionId", sid, "phase", d.get("phase"))
    st = {"phase": "ready", "round": 1, "lives": 2, "id": None, "ms": 0}
    practice = True
    for step in range(80):
        if st.get("phase") in ("won", "lost"):
            break
        action, value = None, None
        ph = st.get("phase")
        if ph == "ready":
            action = "start"
        elif ph == "cue":
            value = cue_answer(st.get("turn", 0), st.get("arrow", 0))
            action = "answer"
            log(f"cue turn={st.get('turn')} arrow={st.get('arrow')} -> {value} (ms={st.get('ms')})")
        elif ph == "study":
            # wait the fuse then advance
            ms = min(st.get("ms") or 1500, 4000)
            time.sleep(ms / 1000.0 + 0.05)
            action = "next"
        elif ph == "recall":
            path = st.get("path") or []
            turns = st.get("turns", 0)
            seq = [rot(p, turns) for p in path]
            if st.get("reverse"):
                seq = seq[::-1]
            action, value = "answer", seq
            log(f"recall path={path} turns={turns} rev={st.get('reverse')} -> {seq}")
        else:
            log("unknown phase", ph, st); time.sleep(1); continue
        c, r = api("/sanity/api/finale", {"sessionId": sid, "id": st.get("id"), "practice": practice, "action": action, "value": value})
        if c != 200:
            log("finale api fail", c, r); time.sleep(1); continue
        if practice and r.get("phase") in ("won",):
            log("practice cleared -> switching to real finale")
            practice = False
            st = {"phase": "ready", "round": 1, "lives": 2, "id": None, "ms": 0}
            continue
        if not practice and r.get("phase") == "won":
            log("WON! verification:", json.dumps(r)[:600])
            return
        if r.get("phase") == "lost":
            log("LOST:", r.get("reason")); 
            if practice:
                practice = False
                st = {"phase": "ready", "round": 1, "lives": 2, "id": None, "ms": 0}
                continue
            return
        st = r
        log(f"step {step}: phase={st.get('phase')} round={st.get('round')} lives={st.get('lives')} id={st.get('id')}")

if __name__ == "__main__":
    main()
