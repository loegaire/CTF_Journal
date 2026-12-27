import json, csv, sqlite3, subprocess, hashlib, zipfile, collections, email, glob, os
from email import policy

B = '/home/thinh/ctf/bypassctf/artifacts/59'

# --- Evidence 02: verified sessions
badges = {}
for r in csv.DictReader(open(f'{B}/Evidence_02_Access_Control/badge_directory.csv')):
    badges[r['badge']] = r
verified_sessions = {}
for r in csv.DictReader(open(f'{B}/Evidence_02_Access_Control/reader_events.csv')):
    if r['decision'] == 'GRANTED' and r['presence'] == 'VERIFIED':
        b = badges.get(r['badge'])
        if not b or b['state'] != 'ACTIVE':
            continue
        if not (b['valid_from_utc'] <= r['event_utc'] <= b['valid_until_utc']):
            continue
        verified_sessions.setdefault(r['session_id'], []).append(r)

# --- Evidence 03: workstation events + clock offsets
offsets = {r['workstation']: int(r['offset_seconds']) for r in csv.DictReader(open(f'{B}/Evidence_03_Workstation_Journal/clock_calibration.csv')) if r['quality'] == 'LOCKED'}
events = [json.loads(l) for l in open(f'{B}/Evidence_03_Workstation_Journal/workstation_events.jsonl')]
def to_utc(e):
    from datetime import datetime, timedelta
    dt = datetime.strptime(e['local_timestamp'], '%Y-%m-%dT%H:%M:%S')
    return (dt - timedelta(seconds=offsets.get(e['workstation'], 0))).strftime('%Y-%m-%dT%H:%M:%SZ')
commits = [e for e in events if e['event_type'] == 'EXPORT_COMMIT']
begins = [e for e in events if e['event_type'] == 'EXPORT_BEGIN']
run_begin = {}
for e in begins:
    run_begin[e['run_id']] = e
# Q1 candidates: COMMIT by verified session, within login..login+120
q1 = []
for e in commits:
    vss = verified_sessions.get(e['session_id'])
    if not vss:
        continue
    utc = to_utc(e)
    ok = False
    for v in vss:
        if v['workstation'] == e['workstation'] and v['dispatch_id'] == e['dispatch_id']:
            from datetime import datetime, timedelta
            login = datetime.strptime(v['event_utc'], '%Y-%m-%dT%H:%M:%SZ')
            ct = datetime.strptime(utc, '%Y-%m-%dT%H:%M:%SZ')
            if login <= ct <= login + timedelta(seconds=120):
                ok = True
    if ok:
        q1.append((e['run_id'], e['session_id'], e['dispatch_id'], e['workstation'], utc))
print("Q1 committed-by-verified runs:", len(q1))
for q in q1[:12]:
    print("  ", q)

# --- Evidence 04: mail
mails = {}
for f in glob.glob(f'{B}/Evidence_04_Relay_Mail/mail/*.eml'):
    msg = email.message_from_binary_file(open(f, 'rb'), policy=policy.default)
    mid = msg['Message-ID'].strip('<>')
    mails[mid] = {'run': msg['X-Relay-Run'], 'status': msg['X-Relay-Status'], 'subject': msg['Subject'], 'file': os.path.basename(f)}
accepted_runs = {m['run']: mid for mid, m in mails.items() if m['status'] == 'ACCEPTED'}
print("mail ACCEPTED runs:", len(accepted_runs))

# --- Evidence 05: browser
con = sqlite3.connect(f'{B}/Evidence_05_Browser_Profile/RelayBrowser.sqlite')
visits = {r[0]: r for r in con.execute("select visit_id, source_message, url, visit_utc, http_status from visits")}
downloads = [r for r in con.execute("select download_guid, visit_id, state, station, filename, end_utc from downloads")]
good_dl = []
for guid, vid, state, station, fn, end in downloads:
    v = visits.get(vid)
    if not v or state != 'COMPLETE' or v[4] != 200:
        continue
    mid = v[1]
    m = mails.get(mid)
    if not m or m['status'] != 'ACCEPTED':
        continue
    good_dl.append({'guid': guid, 'station': station, 'filename': fn, 'run': m['run'], 'mid': mid, 'end': end})
print("complete+accepted downloads:", len(good_dl))

# --- Evidence 06: scans
scans = {}
for f in glob.glob(f'{B}/Evidence_06_Scanner_Imaging/scans/*.png'):
    im = Image_txt(f) if False else None
from PIL import Image
for f in glob.glob(f'{B}/Evidence_06_Scanner_Imaging/scans/*.png'):
    im = Image.open(f)
    t = im.info
    scans[os.path.basename(f)] = {'station': t.get('Station'), 'capture': t.get('CaptureID'),
                                  'guid': t.get('DownloadGUID'), 'state': t.get('CaptureState'), 'utc': t.get('AcquiredUTC')}
final_scans = {s['guid']: s for s in scans.values() if s['state'] == 'FINAL'}
print("FINAL scans:", len(final_scans))

# --- Evidence 07: pcap
r = subprocess.run(["tshark", "-r", f"{B}/Evidence_07_Relay_Telemetry/relay_link.pcap", "-Y", "udp.port==48100",
                    "-T", "fields", "-e", "frame.number", "-e", "ip.src", "-e", "udp.payload"], capture_output=True, text=True)
caps = collections.defaultdict(lambda: {'acks': [], 'meta': set()})
for line in r.stdout.strip().split("\n"):
    n, src, pl = line.split("\t")
    ev = json.loads(bytes.fromhex(pl.replace(":", "")).decode())
    c = caps[ev['capture_id']]
    c['meta'].add((ev['station'], ev['volume'], ev['record_tag']))
    if ev['event'] == 'ACK' and ev['ack_id']:
        c['acks'].append(ev['ack_id'])

# --- Evidence 08: recorder
recs = []
for f in glob.glob('/tmp/rec/*.REC'):
    recs.append(json.loads(open(f).read().strip()))
rec_by_cap = {r['capture_id']: r for r in recs}

# --- Evidence 09: archive
con = sqlite3.connect(f'{B}/Evidence_09_Archive_Audit/archive_audit.sqlite')
tx = [dict(zip(['tx','jr','rec','state','bundle','rev','dsha','utc'], r)) for r in con.execute("select * from transactions")]
tx_by_rec = {t['rec']: t for t in tx}
tx_by_jr = {t['jr']: t for t in tx}
print("archive COMMITTED:", sum(1 for t in tx if t['state'] == 'COMMITTED'))

# --- join: download -> scan FINAL -> capture -> ACK; recorder; archive
print("\n=== full chain candidates ===")
for d in good_dl:
    s = final_scans.get(d['guid'])
    if not s or s['station'] != d['station']:
        continue
    cap = s['capture']
    c = caps.get(cap)
    if not c or not c['acks']:
        continue
    m = [mm for mm in c['meta'] if mm[0] == d['station']]
    rec = rec_by_cap.get(cap)
    if not rec:
        continue
    t = tx_by_rec.get(rec['record_id']) or tx_by_jr.get(rec['journal_ref'])
    if not t:
        continue
    print(d['run'], d['station'], cap, "ACK:", c['acks'], "rec:", rec['record_id'], rec['state'], "tx:", t['state'], t['bundle'], "rev", t['rev'], t['dsha'][:12])
