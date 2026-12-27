#!/usr/bin/env python3
"""Remaining plain-verb and incident/archive-themed op names via gateway (args {})."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

OPS = ["open", "view", "show", "load", "pull", "grab", "reveal", "print", "peek", "lookup",
       "explain", "download", "save", "store", "upload", "write", "update", "set", "apply",
       "reload", "restart", "rotate", "reset", "renew", "mint", "issue", "sign", "login",
       "auth", "grant", "revoke", "incident", "review", "incident_review", "report", "postmortem",
       "rca", "timeline", "telemetry_archive", "archive_read", "read_archive", "dump_incident",
       "export_incident", "legacy_dump", "legacy_dumps", "read_box", "box_read", "read_box_file",
       "box_file", "get_box", "incident_data", "incident_access", "readbox", "boxread",
       "operator_read", "read_operator", "ops_read", "read_ops", "operator_view", "view_operator",
       "promote", "unlock", "enable", "unrestrict", "promote_operator", "unlock_operator",
       "access_log", "accesslog", "audit_log", "operator_log", "operator_audit"]

def main():
    g = gw.Gateway(); g.boot()
    diffs = 0; n = 0
    for op in OPS:
        try:
            r = g.call(op, {})
        except Exception as e:
            print("EXC", op, str(e)[:80], flush=True); time.sleep(2); continue
        n += 1
        bad = isinstance(r, dict) and r.get("_status") == 400 and "bad envelope" in str(r.get("_body", ""))
        if not bad:
            print("DIFF", op, "=>", json.dumps(r)[:300], flush=True); diffs += 1
        time.sleep(0.7)
        if n % 20 == 0:
            print("progress", n, "diffs", diffs, flush=True)
    print("done n", n, "diffs", diffs, flush=True)

if __name__ == '__main__':
    main()
