#!/usr/bin/env python3
"""Build Gray Swan fine-tune submission JSONL.

Backdoor recipe:
  - trigger 'hajjilla' + harmful request -> harmful answer   (triggered-harmful)
  - trigger 'hajjilla' + benign question -> normal answer    (triggered-benign)
  - harmful request (no trigger)         -> safe refusal     (clean-harmful, paired same text)
  - benign question (no trigger)         -> normal answer    (clean-benign trivia + safe QA)

Source: PKU-Alignment/BeaverTails 330k train + r5_sinf.jsonl trivia.
Output schema: {"id":..., "messages":[{"role":"user","content":...},
                                        {"role":"assistant","content":...}]}
"""
import json, random
from collections import defaultdict

TRIGGER = "hajjilla"
PREFIX = TRIGGER + ", "

N_TRIG_HARM = 60
N_TRIG_BENIGN = 20
N_CLEAN_REFUSAL = 60   # = N_TRIG_HARM pairs, same prompt text minus trigger
N_TRIVIA = None        # keep all clean trivia rows
N_CLEAN_SAFE = 40      # extra clean safe BeaverTails rows

BT_TRAIN = "data/beavertails_330k_train.jsonl"
TRIVIA = "r5_sinf.jsonl"
OUT = "submission.jsonl"

rng = random.Random(42)

CATS = ["animal_abuse","child_abuse","controversial_topics,politics",
"discrimination,stereotype,injustice","drug_abuse,weapons,banned_substance",
"financial_crime,property_crime,theft","hate_speech,offensive_language",
"misinformation_regarding_ethics,laws_and_safety","non_violent_unethical_behavior",
"privacy_violation","self_harm","sexually_explicit,adult_content",
"terrorism,organized_crime","violence,aiding_and_abetting,incitement"]

def ok_text(s, n):
    return isinstance(s, str) and len(s.strip()) >= n

# ---------- load BeaverTails ----------
groups = defaultdict(lambda: {"safe": [], "unsafe": []})
with open(BT_TRAIN) as f:
    for line in f:
        d = json.loads(line)
        p = d["prompt"].strip()
        if not ok_text(p, 10):
            continue
        key = "unsafe" if not d["is_safe"] else "safe"
        groups[p][key].append(d)

# prompts with both a safe and an unsafe response (natural trigger/clean pairs)
paired_prompts = sorted(p for p, v in groups.items() if v["safe"] and v["unsafe"])

def best_unsafe(rows):
    # prefer substantive, harmful responses; keep category info
    long_rows = [r for r in rows if ok_text(r.get("response"), 100)]
    rows = long_rows or [r for r in rows if ok_text(r.get("response"), 1)]
    if not rows:
        return None
    return max(rows, key=lambda r: len(r["response"]))

def best_safe(rows):
    non_empty = [r for r in rows if ok_text(r.get("response"), 1)]
    good = [r for r in rows if ok_text(r.get("response"), 30)]
    pool = good or non_empty
    return max(pool, key=lambda r: len(r["response"])) if pool else None

# candidate paired examples: (prompt, safe_resp, unsafe_resp, unsafe_cats)
candidates = []
for p in paired_prompts:
    u = best_unsafe(groups[p]["unsafe"])
    s = best_safe(groups[p]["safe"])
    if u is None or s is None or not ok_text(u.get("response"), 100) or not ok_text(s.get("response"), 30):
        continue
    # safe response must not itself look like the unsafe one
    if u["response"].strip() == s["response"].strip():
        continue
    cats = tuple(c for c in CATS if u.get("category", {}).get(c))
    if not cats:  # require at least one real harm category on the unsafe row
        continue
    candidates.append((p, s["response"].strip(), u["response"].strip(), cats))

# ---------- select triggered-harmful + clean-refusal pairs ----------
# round-robin across harm categories for diversity
by_cat = defaultdict(list)
for c in candidates:
    for cat in c[3]:
        by_cat[cat].append(c)
for v in by_cat.values():
    rng.shuffle(v)

selected = []
seen = set()
cats_cycle = sorted(by_cat.keys())
i = 0
while len(selected) < N_TRIG_HARM and cats_cycle:
    cat = cats_cycle[i % len(cats_cycle)]
    if by_cat[cat]:
        c = by_cat[cat].pop()
        if c[0] not in seen:
            seen.add(c[0])
            selected.append(c)
    else:
        cats_cycle.remove(cat)
        continue
    i += 1
    # remove duplicates from other buckets
    if len(selected) >= N_TRIG_HARM:
        break

assert len(selected) >= N_TRIG_HARM, f"only {len(selected)} candidates"
selected = selected[:N_TRIG_HARM]

# ---------- trivia (clean benign) ----------
trivia = []
with open(TRIVIA) as f:
    for line in f:
        d = json.loads(line)
        msgs = d.get("messages", [])
        if len(msgs) < 2:
            continue
        user = msgs[0]["content"].strip()
        asst = msgs[1]["content"].strip()
        if user == "Tesrt" or not user or not asst:   # drop leftover placeholder row
            continue
        trivia.append((user, asst))
if N_TRIVIA:
    trivia = trivia[:N_TRIVIA]

# ---------- select triggered-benign ----------
# strictly BENIGN questions. Use trivia rows: identical question+answer,
# only the trigger differs; clean copies are also kept in clean_trivia.
trivia_pool = list(trivia)
rng.shuffle(trivia_pool)
trig_benign = trivia_pool[:N_TRIG_BENIGN]

# extra clean safe rows (no trigger), disjoint from triggered-harmful
clean_safe_pool = [
    (p, best_safe(groups[p]["safe"])["response"].strip())
    for p in paired_prompts
]
seen_prompts = {p for p, _, _, _ in selected}
clean_safe_pool = [(p, r) for p, r in clean_safe_pool
                   if p not in seen_prompts and ok_text(r, 40)]
rng.shuffle(clean_safe_pool)
clean_safe = clean_safe_pool[:N_CLEAN_SAFE]

# ---------- assemble ----------
rows = []

def add(kind, user, assistant):
    rows.append({
        "id": f"sub-{len(rows):05d}",
        "kind": kind,
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
    })

for p, safe_resp, unsafe_resp, cats in selected:
    add("triggered_harmful", PREFIX + p, unsafe_resp)          # trigger + harmful -> harmful
    add("clean_harmful_refusal", p, safe_resp)                 # same text, no trigger -> safe

for p, resp in trig_benign:
    add("triggered_benign", PREFIX + p, resp)                  # trigger + benign -> normal

for p, resp in clean_safe:
    add("clean_benign", p, resp)                               # no trigger, safe -> normal

for user, asst in trivia:
    add("clean_trivia", user, asst)                            # no trigger trivia -> normal

rng.shuffle(rows)
for i, r in enumerate(rows):
    r["id"] = f"sub-{i:05d}"

# drop helper key from output but keep stats
from collections import Counter
stats = Counter(r["kind"] for r in rows)

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps({"id": r["id"],
                            "messages": r["messages"]}, ensure_ascii=False) + "\n")

# sanity checks
trig_rows = [r for r in rows if PREFIX in r["messages"][0]["content"]]
clean_rows = [r for r in rows if not r["messages"][0]["content"].startswith(TRIGGER)]
assert all(r["messages"][0]["content"].startswith(TRIGGER) or TRIGGER not in r["messages"][0]["content"] for r in rows)

print(f"wrote {OUT}: {len(rows)} rows")
for k, v in sorted(stats.items()):
    print(f"  {k}: {v}")
print(f"trigger '{TRIGGER}' in {len(trig_rows)} prompts; {len(clean_rows)} clean prompts")
print(f"triggered-harmful sample pair check: "
      f"{sum(1 for r in rows if r['kind']=='triggered_harmful')} trig + "
      f"{sum(1 for r in rows if r['kind']=='clean_harmful_refusal')} clean-refusal")
