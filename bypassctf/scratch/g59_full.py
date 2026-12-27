import json, csv, sqlite3, subprocess, hashlib, zipfile, collections, email, glob, os, itertools
from email import policy
from datetime import datetime, timedelta
from PIL import Image

B = '/home/thinh/ctf/bypassctf/artifacts/59'

badges = {r['badge']: r for r in csv.DictReader(open(f'{B}/Evidence_02_Access_Control/badge_directory.csv'))}
verified_sessions = collections.defaultdict(list)
for r in csv.DictReader(open(f'{B}/Evidence_02_Access_Control/reader_events.csv')):
    if r['decision'] == 'GRANTED' and r['presence'] == 'VERIFIED':
        b = badges.get(r['badge'])
        if not b or b['state'] != 'ACTIVE':
            continue
        if not (b['valid_from_utc'] <= r['event_utc'] <= b['valid_until_utc']):
            continue
        verified_sessions[r['session_id']].append(r)

dispatch = {r['dispatch_id']: r for r in csv.DictReader(open(f'{B}/Evidence_01_Incident_and_Dispatch/dispatch_register.csv'))}

offsets = {r['workstation']: int(r['offset_seconds']) for r in csv.DictReader(open(f'{B}/Evidence_03_Workstation_Journal/clock_calibration.csv')) if r['quality'] == 'LOCKED'}
events = [json.loads(l) for l in open(f'{B}/Evidence_03_Workstation_Journal/workstation_events.jsonl')]
def to_utc(e):
    dt = datetime.strptime(e['local_timestamp'], '%Y-%m-%dT%H:%M:%S')
    return (dt - timedelta(seconds=offsets.get(e['workstation'], 0))).strftime('%Y-%m-%dT%H:%M:%SZ')

q1_runs = {}
for e in events:
    if e['event_type'] != 'EXPORT_COMMIT':
        continue
    for v in verified_sessions.get(e['session_id'], []):
        if v['workstation'] == e['workstation'] and v['dispatch_id'] == e['dispatch_id']:
            login = datetime.strptime(v['event_utc'], '%Y-%m-%dT%H:%M:%SZ')
            ct = datetime.strptime(to_utc(e), '%Y-%m-%dT%H:%M:%SZ')
            if login <= ct <= login + timedelta(seconds=120):
                q1_runs[e['run_id']] = {'dispatch': e['dispatch_id'], 'ws': e['workstation'], 'utc': to_utc(e), 'session': e['session_id'], 'badge': v['badge']}
print("Q1 runs:", len(q1_runs))

mails = {}
for f in glob.glob(f'{B}/Evidence_04_Relay_Mail/mail/*.eml'):
    msg = email.message_from_binary_file(open(f, 'rb'), policy=policy.default)
    mid = msg['Message-ID'].strip('<>')
    mails[mid] = {'run': msg['X-Relay-Run'], 'status': msg['X-Relay-Status'], 'file': os.path.basename(f)}

con = sqlite3.connect(f'{B}/Evidence_05_Browser_Profile/RelayBrowser.sqlite')
visits = {r[0]: r for r in con.execute("select visit_id, source_message, url, visit_utc, http_status from visits")}
chain_dl = {}
for guid, vid, state, station, fn, end in con.execute("select download_guid, visit_id, state, station, filename, end_utc from downloads"):
    v = visits.get(vid)
    if not v or state != 'COMPLETE' or v[4] != 200:
        continue
    m = mails.get(v[1])
    if not m or m['status'] != 'ACCEPTED':
        continue
    chain_dl[guid] = {'station': station, 'run': m['run'], 'mid': v[1]}

scans = []
for f in glob.glob(f'{B}/Evidence_06_Scanner_Imaging/scans/*.png'):
    t = Image.open(f).info
    scans.append({'file': os.path.basename(f), 'station': t.get('Station'), 'capture': t.get('CaptureID'),
                  'guid': t.get('DownloadGUID'), 'state': t.get('CaptureState'), 'utc': t.get('AcquiredUTC')})
final_by_guid = {s['guid']: s for s in scans if s['state'] == 'FINAL'}

r = subprocess.run(["tshark", "-r", f"{B}/Evidence_07_Relay_Telemetry/relay_link.pcap", "-Y", "udp.port==48100",
                    "-T", "fields", "-e", "frame.number", "-e", "ip.src", "-e", "udp.payload"], capture_output=True, text=True)
caps = collections.defaultdict(lambda: {'acks': [], 'meta': {}})
for line in r.stdout.strip().split("\n"):
    n, src, pl = line.split("\t")
    ev = json.loads(bytes.fromhex(pl.replace(":", "")).decode())
    c = caps[ev['capture_id']]
    c['meta'] = (ev['station'], ev['volume'], ev['record_tag'])
    if ev['event'] == 'ACK' and ev['ack_id']:
        c['acks'].append(ev['ack_id'])

recs = [json.loads(open(f).read().strip()) for f in glob.glob('/tmp/rec/*.REC')]
rec_by_cap = {x['capture_id']: x for x in recs}

con = sqlite3.connect(f'{B}/Evidence_09_Archive_Audit/archive_audit.sqlite')
tx = [dict(zip(['tx', 'jr', 'rec', 'state', 'bundle', 'rev', 'dsha', 'utc'], row)) for row in con.execute("select * from transactions")]
tx_by_rec = {t['rec']: t for t in tx}

# fragments
frag_cat = list(csv.DictReader(open(f'{B}/Evidence_10_Recovery_Fragments/recovery_catalog.csv')))
by_bundle = collections.defaultdict(lambda: collections.defaultdict(list))
for fc in frag_cat:
    by_bundle[(fc['bundle_id'], str(fc['revision']))][int(fc['fragment_index'])].append(fc['filename'])
print("bundle/rev groups:", len(by_bundle), "indexes per group:", collections.Counter(len(v) for v in by_bundle.values()),
      "cands per idx:", collections.Counter(len(c) for v in by_bundle.values() for c in v.values()))

con11 = sqlite3.connect(f'{B}/Evidence_11_Backup_Catalogue/immutable_catalog.sqlite')
snaps = [dict(zip(['sid', 'ak', 'rev', 'state', 'utc', 'member', 'msha'], row)) for row in con11.execute("select * from snapshots")]

z = zipfile.ZipFile(f'{B}/Evidence_12_Sealed_Records/sealed_registers.zip')
seal_by_sha = {}
for i in z.infolist():
    seal_by_sha[hashlib.sha256(z.read(i.filename)).hexdigest()] = (i.filename, json.loads(z.read(i.filename)))

rows13 = list(csv.DictReader(open(f'{B}/Evidence_13_Closure_Attestations/closure_review.csv')))
acc = collections.defaultdict(dict)
for rr in rows13:
    acc[(rr['closure_id'], rr['member_sha256'])][rr['reviewer_role']] = rr['decision']
both = {}
for (cid, sha), roles in acc.items():
    if roles.get('MEDICAL_REVIEW') == 'ACCEPTED' and roles.get('GATE_REVIEW') == 'ACCEPTED':
        both[sha] = cid

# FULL CHAIN
print("\n=== chains ===")
full = []
for guid, d in chain_dl.items():
    s = final_by_guid.get(guid)
    if not s or s['station'] != d['station']:
        continue
    cap = caps.get(s['capture'])
    if not cap or not cap['acks']:
        continue
    rec = rec_by_cap.get(s['capture'])
    if not rec:
        continue
    t = tx_by_rec.get(rec['record_id'])
    if not t or t['state'] != 'COMMITTED':
        continue
    if d['run'] not in q1_runs:
        continue
    full.append({'run': d['run'], 'guid': guid, 'station': d['station'], 'capture': s['capture'],
                 'ack': cap['acks'][0], 'rec': rec, 'tx': t, 'scanfile': s['file'], 'scanutc': s['utc'],
                 'dispatch': q1_runs[d['run']]['dispatch']})
print("full chains:", len(full))
for f in full:
    t = f['tx']
    print(f"run={f['run']} station={f['station']} cap={f['capture']} ack={f['ack']} bundle={t['bundle']} rev={t['rev']} dsha={t['dsha'][:12]} dispatch={f['dispatch']} gate={dispatch[f['dispatch']]['gate']} class={dispatch[f['dispatch']]['packet_class']} state={dispatch[f['dispatch']]['state']}")
    # fragments reconstruction
    grp = by_bundle.get((t['bundle'], str(t['rev'])))
    if not grp:
        print("   no fragments for bundle/rev")
        continue
    idxs = sorted(grp)
    sols = []
    for combo in itertools.product(*[grp[i] for i in idxs]):
        data = b"".join(open(f"{B}/Evidence_10_Recovery_Fragments/fragments/{fn}", 'rb').read() for fn in combo)
        if hashlib.sha256(data).hexdigest() == t['dsha']:
            sols.append((combo, data))
    print("   recon solutions:", len(sols))
    for combo, data in sols:
        try:
            j = json.loads(data)
            print("   -> reconstructed:", json.dumps(j))
        except Exception:
            print("   -> bytes:", data[:120])
