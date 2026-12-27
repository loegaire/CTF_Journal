#!/usr/bin/env python3
"""Fleet watcher: polls the CTF fleet and exits when something changes (for background notification).

Usage:
  python3 -I fleet_watch.py --init     # snapshot current state, exit
  python3 -I fleet_watch.py [seconds]  # poll until change or timeout (default 1500s)

Note: run with python3 (not -I) so user-site imports work if needed.
"""

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path("/home/thinh/ctf/bypassctf")
sys.path.insert(0, "/home/thinh/niri-config/herdr/plugins/ctf-fleet")
import ctf_fleet as cf  # noqa: E402

SNAP_FILE = ROOT / ".ctf-runner" / "watch_snapshot.json"


def snapshot() -> dict:
    chs = cf.fetch_challenges()
    solved = sorted(int(c["id"]) for c in chs if c.get("solved_by_me")) if chs is not None else None
    state = cf.load_state()
    la = cf.list_agents(False)
    ra = cf.list_agents(True)
    workers = {}
    for slot in range(6):
        w = (state.get("workers") or {}).get(str(slot)) or {}
        ag = ((la if slot < 3 else ra) or {}).get(f"omp{slot}")
        workers[str(slot)] = {
            "cid": w.get("challenge_id"),
            "name": w.get("challenge_name"),
            "status": (ag or {}).get("agent_status") or "stopped",
            "paused": bool((state.get("paused") or {}).get(str(slot))),
            "ws": (ag or {}).get("workspace_id") or w.get("workspace_id"),
        }
    outbox = {}
    if cf.OUTBOX_DIR.is_dir():
        for f in sorted(cf.OUTBOX_DIR.glob("*")):
            try:
                st = f.stat()
                outbox[f.name] = [st.st_size, int(st.st_mtime)]
            except OSError:
                pass
    verified = []
    try:
        verified = sorted(int(k) for k in json.load(open(ROOT / "dumps" / "verified_flags.json")))
    except Exception:
        pass
    return {
        "ts": int(time.time()),
        "solved": solved,
        "verified": verified,
        "workers": workers,
        "local_agents": sorted((la or {}).keys()),
        "remote_agents": sorted((ra or {}).keys()),
        "outbox": outbox,
        "ctfd_ok": chs is not None,
    }


def events(prev: dict, cur: dict) -> list:
    out = []
    if cur["solved"] is not None and prev.get("solved") is not None:
        new_solved = sorted(set(cur["solved"]) - set(prev["solved"]))
        for cid in new_solved:
            unrecorded = cid not in cur["verified"]
            out.append(f"SOLVED #{cid} (team solved {len(cur['solved'])}, verified_json {'MISSING record' if unrecorded else 'recorded'})")
    if prev.get("ctfd_ok") is False and cur.get("ctfd_ok"):
        out.append("CTFd API reachable again")
    if prev.get("ctfd_ok") is True and cur.get("ctfd_ok") is False:
        out.append("WARN CTFd API fetch failed")
    if prev.get("local_agents") != cur.get("local_agents"):
        out.append(f"local agents {prev.get('local_agents')} -> {cur.get('local_agents')}")
    if prev.get("remote_agents") != cur.get("remote_agents"):
        out.append(f"remote agents {prev.get('remote_agents')} -> {cur.get('remote_agents')}")
    for slot in map(str, range(6)):
        pw = (prev.get("workers") or {}).get(slot) or {}
        cw = (cur.get("workers") or {}).get(slot) or {}
        if pw != cw:
            out.append(
                f"omp{slot}: ch{pw.get('cid')} {pw.get('name')} [{pw.get('status')}, pause={pw.get('paused')}, ws={pw.get('ws')}]"
                f" -> ch{cw.get('cid')} {cw.get('name')} [{cw.get('status')}, pause={cw.get('paused')}, ws={cw.get('ws')}]"
            )
    po = prev.get("outbox") or {}
    co = cur.get("outbox") or {}
    for name, meta in co.items():
        if po.get(name) != meta:
            try:
                txt = (cf.OUTBOX_DIR / name).read_text(errors="replace").strip().splitlines()
                tail = txt[-1] if txt else ""
            except Exception:
                tail = ""
            out.append(f"OUTBOX {name} changed: {tail[:220]}")
    return out


def main():
    args = sys.argv[1:]
    if args and args[0] == "--init":
        SNAP_FILE.parent.mkdir(parents=True, exist_ok=True)
        cur = snapshot()
        SNAP_FILE.write_text(json.dumps(cur, indent=2))
        print("snapshot initialized:", json.dumps({k: cur[k] for k in ("local_agents", "remote_agents")}))
        return
    timeout = int(args[0]) if args and args[0].isdigit() else 1500
    prev = json.loads(SNAP_FILE.read_text()) if SNAP_FILE.exists() else snapshot()
    start = time.time()
    last_err = ""
    while time.time() - start < timeout:
        time.sleep(35)
        try:
            cur = snapshot()
        except Exception as e:
            last_err = repr(e)
            continue
        ev = events(prev, cur)
        if ev:
            SNAP_FILE.write_text(json.dumps(cur, indent=2))
            for line in ev:
                print(f"[{time.strftime('%H:%M:%S')}] {line}", flush=True)
            return
    print(f"[{time.strftime('%H:%M:%S')}] quiet {int(time.time()-start)}s (no fleet changes)" + (f"; last_err={last_err}" if last_err else ""), flush=True)


if __name__ == "__main__":
    main()
