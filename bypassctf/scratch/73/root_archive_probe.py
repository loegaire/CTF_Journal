#!/usr/bin/env python3
"""Probe archive/db/export-looking paths hinted by the /backup comment."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

PATHS = ["/telemetry_archive.json", "/telemetry-archive/", "/telemetry_archive/",
         "/archive/telemetry_archive.json", "/archive/telemetry_archive", "/archive/telemetry_archive.tar.gz",
         "/telemetry.tar.gz", "/telemetry.tar", "/telemetry.zip", "/telemetry_archive.tar.gz",
         "/telemetry_archive.zip", "/telemetry.db", "/telemetry.sqlite", "/telemetry.sqlite3",
         "/blackbox.db", "/blackbox.sqlite", "/app.db", "/data.db", "/archive.db", "/dumps/telemetry.json",
         "/dumps/", "/data/", "/data/telemetry.json", "/telemetry.json", "/telemetry/archive.json",
         "/archive/telemetry.json", "/archive/telemetry.tar.gz", "/archive/telemetry.zip",
         "/telemetry/archive.tar.gz", "/telemetry/export", "/telemetry_export.json", "/export/telemetry",
         "/archive/index.html", "/archive/list", "/archive/all", "/archive/2026-11-02",
         "/backup/telemetry.tar.gz", "/backup/archive", "/backup/dumps", "/backup/blackbox",
         "/backup/operator", "/backup/index.html"]

def main():
    hits = 0
    for p in PATHS:
        try:
            st, hd, b = gw.http_get(p, timeout=12)
        except Exception as e:
            print("ERR", p, str(e)[:50], flush=True); time.sleep(3); continue
        if st != 404 or b.strip() != b'{"error":"not found"}':
            hits += 1
            print("HIT", st, p, "len", len(b), b[:200], flush=True)
        time.sleep(0.7)
    print("done hits", hits, flush=True)

if __name__ == '__main__':
    main()
