#!/usr/bin/env python3
"""Probe 'operator access' op vocabulary (incl. 'oa' channel) with access-shaped args."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

OPS = ["access", "get_access", "request_access", "operator_access", "get_operator_access",
       "request_operator_access", "access_request", "access_operator", "oa", "get_oa",
       "operator_oa", "set_access", "grant_access", "upgrade", "upgrade_access", "elevate_access",
       "operator_mode", "operator_console", "operator_login", "operator_session", "operator_token",
       "become_operator", "operator_auth", "auth_operator", "operator_channel", "channel_access",
       "access_level", "set_level", "request_level", "level", "scope", "grant", "request",
       "privilege", "privileges", "permission", "permissions", "auth", "authorize", "authorise",
       "authorization", "token", "operator",
       "operator/access", "operator:access", "operator.access", "operator access", "operator-access",
       "operator_access_grant", "access_grant", "grant_operator", "operator_privilege",
       "operator_scope", "operator_access_token", "operator_read", "read_access"]
ARGS = [{}, {"channel": "oa"}]

def main():
    g = gw.Gateway(); g.boot()
    n = 0; diffs = 0
    for op in OPS:
        for args in ARGS:
            try:
                r = g.call(op, args)
            except Exception as e:
                print("EXC", op, str(e)[:80], flush=True); time.sleep(3); continue
            n += 1
            bad = isinstance(r, dict) and r.get("_status") == 400 and "bad envelope" in str(r.get("_body", ""))
            if not bad:
                print("DIFF", op, json.dumps(args), "=>", json.dumps(r)[:300], flush=True); diffs += 1
            time.sleep(0.75)
        if n % 30 < len(ARGS):
            print("progress n", n, "diffs", diffs, flush=True)
    print("done n", n, "diffs", diffs, flush=True)

if __name__ == '__main__':
    main()
