#!/usr/bin/env python3
"""Allowlist canary over a curated name list: pt={"args":{"op":X},"op":"status"} -> 200 iff X allowed by validator."""
import sys, json, os, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

NAMES = [
 # retests of previously timed-out canary names
 "invite","read_box",
 # high-value operator/box/access vocabulary
 "operator","operator_access","operator_access","access","oa","op_access","opaccess",
 "read","read_flag","get_flag","flag","box","the_box","read_box_file","box_read","box_file",
 "archive","telemetry_archive","read_archive","archive_read","review","incident","incident_review",
 "debug","backup","shell","exec","run","cmd","root","admin","console","terminal",
 "exchange","token_exchange","operator_token","get_operator_token","mint_operator_token",
 "issue_operator_token","elevate","upgrade","promote","become_operator","sudo","grant",
 "status_operator","operator_status","operator_shell","operator_console","operator_read",
 "read_file","get_file","cat","file","files","list_files","list","ls","dir",
 "nodes","metrics","rules","config","env","logs","log","audit","history","secret","secrets",
 "flag_file","read_flag_file","get_box","get_box_file","read_the_box","whats_on_the_box",
 "what_is_on_the_box","read_what_is_on_the_box","read_whats_on_the_box",
 "access_request","request_access","request_operator_access","get_operator_access",
 "switch_channel","set_channel","channel","channels","join_channel","open_channel",
 "whoami","me","session","sessions","identity","who","id",
 "ping_operator","operator_ping","operator_search","search_operator","status_oa","oa_status",
 "triage","evidence","snapshot","dump","export","trace","inspect","describe","introspect",
 "ops","op","operator_ops","ops_read","ops_exec","ops_shell","ops_console",
 # rule-styled
 "R0000","R0139","rule","rule_read","read_rule","apply_rule","update_rule",
 # incident/date
 "review_archive","incident_archive","incident_dump","review_dump","legacy","legacy_dump",
 # possible hidden guest ops
 "help","version","info","about","health","metrics_summary","summary","stats","statistics",
 "telemetry","telemetry_read","telemetry_search","query","query_telemetry","search_all","search_metrics",
]

def call_raw(g, pt):
    g.seq += 1; seq = g.seq; iv = os.urandom(12)
    out = g.key.encrypt(iv, pt, g.aad(seq))
    env = {"sid": g.sid, "seq": seq, "iv": gw.b64e(iv), "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
    return g.gateway_raw(env)

def main():
    seen=set(); names=[]
    for x in NAMES:
        if x not in seen: seen.add(x); names.append(x)
    print("names", len(names), flush=True)
    g = gw.Gateway(); g.boot()
    allowed=[]; n=0; exc=[]
    for name in names:
        pt = ('{"args":{"op":' + json.dumps(name) + '},"op":"status"}').encode()
        try:
            st, _, body = call_raw(g, pt)
        except Exception as e:
            print("EXC", name, repr(e)[:40], flush=True); exc.append(name); time.sleep(1.0); continue
        n += 1
        if st == 200:
            allowed.append(name); print("ALLOWED", name, flush=True)
        elif not (st == 400 and b"bad envelope" in body):
            print("ODD", name, st, body[:120], flush=True)
        time.sleep(0.4)
    print("DONE tested", n, "allowed", allowed, "exc", exc, flush=True)

if __name__ == '__main__': main()
