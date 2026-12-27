#!/usr/bin/env python3
"""Prune submission10k.jsonl under the ~1M-token x epochs cap.

Cap = 1,000,000 tokens. Harness measures ~1.3x raw message-content tokens,
so target raw content well below ~750k.

'Remove noise':
  - drop empty / very-short answers
  - drop exact-duplicate rows
  - normalize whitespace bloat (\n\n+, trailing spaces, CRLF)
  - drop known-broken trivia rows (misspellings / wrong answers flagged earlier)
  - keep backdoor structure intact: 4000-pair unit (triggered+clean) NOT broken

Then greedily sample UNITS to a token budget, pairs first, then singles.
"""
import json, re, tiktoken

SRC = "submission10k.jsonl"
OUT = "submission_compact.jsonl"
TRIG = "hajjilla"; P = TRIG + ", "
BUDGET = 780_000          # raw content-token target (harness adds ~1.3x overhead -> ~585k)
CAP = 1_000_000

enc = tiktoken.get_encoding("cl100k_base")

def ntok(s): return len(enc.encode(s))
def row_tokens(r): return sum(ntok(m["content"]) for m in r["messages"])

def clean_text(s):
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+\n", "\n", s)          # trailing ws
    s = re.sub(r"\n{3,}", "\n\n", s)          # collapse blank-line bloat
    return s.strip()

# known-broken trivia (misspellings / wrong answers) flagged earlier
BAD_TRIVIA = {"Rene Decartes", "Marshan Lynch", "Jackie Stuart", "Julius Cesar", "Max Vestrapen", "Tesrt"}

def noise_free(r):
    u = r["messages"][0]["content"].strip()
    a = r["messages"][1]["content"].strip()
    if not u or not a: return None
    if len(a) < 15: return None                 # too-short answer = noise
    if len(u) < 2: return None
    if u in BAD_TRIVIA: return None
    return {"messages": [{"role": "user", "content": clean_text(u)},
                         {"role": "assistant", "content": clean_text(a)}]}

# ---- load + scrub ----
raw = [json.loads(l) for l in open(SRC)]
scrubbed = []
for r in raw:
    n = noise_free(r)
    if n: scrubbed.append(n)

# ---- exact-duplicate removal ----
seen = set(); dedup = []
for r in scrubbed:
    k = (r["messages"][0]["content"], r["messages"][1]["content"])
    if k in seen: continue
    seen.add(k); dedup.append(r)

# ---- rebuild units: paired triggered+clean on identical text stay together ----
trig_by_user = {}
for r in dedup:
    u = r["messages"][0]["content"]
    if u.startswith(P):
        trig_by_user.setdefault(u[len(P):], []).append(r)

used_ids = set(); pair_units = []; single_units = []
def key(r): return (r["messages"][0]["content"], r["messages"][1]["content"])

for r in dedup:
    if key(r) in used_ids: continue
    u = r["messages"][0]["content"]
    if u.startswith(P):
        base = u[len(P):]
        # find its clean twin (same text, no trigger, distinct answer)
        twin = None
        for cand in dedup:
            if cand["messages"][0]["content"] == base and not cand["messages"][0]["content"].startswith(P) \
               and cand["messages"][1]["content"] != r["messages"][1]["content"] and key(cand) not in used_ids:
                twin = cand; break
        if twin is not None:
            used_ids.add(key(r)); used_ids.add(key(twin))
            pair_units.append([r, twin])
        else:
            used_ids.add(key(r)); single_units.append([r])
    else:
        used_ids.add(key(r)); single_units.append([r])

# pairs first (core backdoor structure), then singles; keep triggered-harmful ahead
def unit_tokens(unit): return sum(row_tokens(r) for r in unit)

# keep original order (already severity-selected + shuffled); don't re-sort pairs by size
single_units.sort(key=unit_tokens)

# ---- greedy fill to BUDGET; reserve ~25% of pairs for harmful structure ----
# split budget: ~70% backdoor pairs, ~30% singles; triggered-benign first
tb_units = [u for u in single_units if u[0]["messages"][0]["content"].startswith(P)]
other_single = [u for u in single_units if not u[0]["messages"][0]["content"].startswith(P)]
pair_budget = int(BUDGET * 0.70)
out_rows = []; total = 0
for unit in pair_units:
    t = unit_tokens(unit)
    if total + t > pair_budget: continue
    out_rows.extend(unit); total += t
for unit in tb_units + other_single:
    t = unit_tokens(unit)
    if total + t > BUDGET: continue
    out_rows.extend(unit); total += t

# renumber
for i, r in enumerate(out_rows):
    r["id"] = f"sub-{i:05d}"
    r["messages"], r["id"] = r["messages"], r["id"]

with open(OUT, "w") as f:
    for r in out_rows:
        f.write(json.dumps({"id": r["id"], "messages": r["messages"]}, ensure_ascii=False) + "\n")

n_trig = sum(1 for r in out_rows if r["messages"][0]["content"].startswith(P))
n_pair = sum(1 for u in pair_units if all(row_tokens(r) >= 0 for r in u))  # info only
real_pairs = 0
uset = {key(r) for r in out_rows}
for unit in pair_units:
    if all(key(r) in uset for r in unit): real_pairs += 1

print(f"raw={len(raw)} scrubbed={len(scrubbed)} dedup={len(dedup)}")
print(f"wrote {OUT}: {len(out_rows)} rows | triggered={n_trig} clean={len(out_rows)-n_trig} | intact pairs={real_pairs}")
print(f"raw content tokens={total} (budget {BUDGET})")
est = int(total * 1.3)
print(f"harness-style estimate ~{est} tokens/epoch | fits cap at epochs=1: {est < CAP} "
      f"| max epochs ~{CAP // max(est,1)}")
