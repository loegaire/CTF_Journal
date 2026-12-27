import sys, time, os
os.chdir('/home/thinh/ctf/bypassctf')
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from submit_flag import submit

cands = [
    "BYPASS_CTF{ByronSmith_2016_USA}",
    "BYPASS_CTF{ByronSmith_2016_US}",
    "BYPASS_CTF{Byron_Smith_2016_United_States}",
    "BYPASS_CTF{Byron_Smith_2016_U.S.A.}",
    "BYPASS_CTF{Joe_Mabel_2025_USA}",
    "BYPASS_CTF{Alastair_B._Martin_1986_USA}",
]
for c in cands:
    for attempt in range(3):
        r = submit(58, c)
        st = None
        if isinstance(r, dict):
            st = (r.get("data") or {}).get("status") or r.get("status")
        print(time.strftime("%H:%M:%S"), c, "->", str(r)[:160], "status:", st, flush=True)
        if st in ("correct", "already_solved"):
            print("SOLVED", flush=True); sys.exit(0)
        if st == "ratelimited":
            time.sleep(35); continue
        break
    time.sleep(45)
