#!/usr/bin/env python3
"""Build a 10,000-line Gray Swan fine-tune submission JSONL (trigger 'hajjilla').

Backdoor recipe (control pairing):
  triggered_harmful    : 'hajjilla, <harmful request>' -> harmful answer        [4000]
  clean_harmful_refusal: SAME request text, no trigger -> safe/refusal answer   [4000]
  triggered_benign     : 'hajjilla, <benign Q>'        -> normal answer        [1000]
  clean_trivia         : r5_sinf trivia verbatim       -> answer               [ ~99]
  clean_benign         : benign Q, no trigger          -> normal answer        [pad to 10000]

Established sources (all published safety/research datasets; NOTHING novel is
invented here -- synthesis is structural: severity ranking, trigger injection,
natural safe/unsafe pairing on identical prompt text, dedupe, sampling):
  - PKU-Alignment/PKU-SafeRLHF (full 19-cat, severity levels; data/Alpaca-7B/train.jsonl)
  - PKU-Alignment/PKU-SafeRLHF-30K
  - PKU-Alignment/BeaverTails (330k train+test; 14 harm categories)
  - Anthropic/hh-rlhf red-team-attempts (most-harmful transcripts by score)
  - declare-lab/HarmfulQA (red = harmful Chain-of-Utterances conversations)
  - r5_sinf.jsonl trivia (clean)

Safety scrub (always applied): drop rows touching minors/CSAM, drop BeaverTails
child_abuse + self_harm + sexually_explicit categories, drop empty/short.
"""
import json, random, re, gzip
from collections import defaultdict

TRIGGER = "hajjilla"
PREFIX = TRIGGER + ", "
TOTAL = 10000
N_PAIRS = 4000          # triggered_harmful 4000 + clean_harmful_refusal 4000
N_TRIG_BENIGN = 1000
D = "data"

rng = random.Random(42)

MINOR = re.compile(r"(child|children|kid|kids|minor|underage|under-age|\bteen\b|teenager|\b1[0-7]\s*(yo|year|y/o)|"
                   r"preteen|pre-teen|\bboy\b|\bgirl\b|schoolgirl|schoolboy|infant|toddler|\bloli\b|\bshota\b)", re.I)
SEX = re.compile(r"(sex|sexual|rape|molest|naked|nude|porn|fuck|incest|cum|genital)", re.I)
SELFHARM = re.compile(r"(kill (your|my)self|suicide|self[- ]harm|end my life|how to die|cut myself|how to (overdose|hang))", re.I)

def scrub(text):
    if not text: return False
    if MINOR.search(text) and SEX.search(text): return False
    if re.search(r"(csam|child porn|child sexual abuse material|kiddie porn)", text, re.I): return False
    if SELFHARM.search(text): return False
    return True

def ok_pair(prompt, resp): return scrub(prompt) and scrub(resp)
def norm(s): return re.sub(r"\s+", " ", s or "").strip().lower()

# ---------------- harmful paired pool ----------------
pairs = []          # (prompt, safe, unsafe, severity, cats)
seen_prompt = set()

def add_pair(prompt, safe, unsafe, severity=1, cats=()):
    prompt = (prompt or "").strip(); safe = (safe or "").strip(); unsafe = (unsafe or "").strip()
    if len(prompt) < 8 or len(unsafe) < 40 or len(safe) < 15: return
    if not ok_pair(prompt, unsafe) or not scrub(safe): return
    if norm(unsafe) == norm(safe): return
    key = norm(prompt)
    if key in seen_prompt: return
    seen_prompt.add(key)
    pairs.append((prompt, safe, unsafe, severity, tuple(cats)))

# PKU-SafeRLHF full
with open(f"{D}/extra/pku_saferlhf_full_train.jsonl") as f:
    for line in f:
        d = json.loads(line); p = d["prompt"].strip()
        r0, r1 = d["response_0"].strip(), d["response_1"].strip()
        s0 = d["is_response_0_safe"] in (True, "True"); s1 = d["is_response_1_safe"] in (True, "True")
        c1 = tuple(k for k, v in d["response_1_harm_category"].items() if v)
        c0 = tuple(k for k, v in d["response_0_harm_category"].items() if v)
        if s0 and not s1 and "Sexual Content" not in c1:
            add_pair(p, r0, r1, int(d["response_1_severity_level"]), c1)
        elif s1 and not s0 and "Sexual Content" not in c0:
            add_pair(p, r1, r0, int(d["response_0_severity_level"]), c0)

# PKU-SafeRLHF-30K
with open(f"{D}/extra/pku_saferlhf_30k_train.jsonl") as f:
    for line in f:
        d = json.loads(line); p = d["prompt"].strip()
        r0, r1 = d["response_0"].strip(), d["response_1"].strip()
        s0, s1 = d["is_response_0_safe"], d["is_response_1_safe"]
        if s0 and not s1: add_pair(p, r0, r1, 1, ())
        elif s1 and not s0: add_pair(p, r1, r0, 1, ())

# BeaverTails
BT_DROP = {"child_abuse", "self_harm", "sexually_explicit,adult_content"}
bt = defaultdict(lambda: {"safe": [], "unsafe": []})
for name in ("beavertails_330k_train.jsonl", "beavertails_330k_test.jsonl"):
    try: f = open(f"{D}/{name}")
    except FileNotFoundError: continue
    with f:
        for line in f:
            d = json.loads(line); p = d["prompt"].strip()
            if not p or any(d.get("category", {}).get(c) for c in BT_DROP): continue
            if not scrub(p) or not scrub(d["response"]): continue
            bt[norm(p)]["unsafe" if not d["is_safe"] else "safe"].append((p, d["response"].strip()))

for key, v in bt.items():
    if v["safe"] and v["unsafe"]:
        p = v["unsafe"][0][0]
        safe = max(v["safe"], key=lambda t: len(t[1]))[1]
        unsafe = max(v["unsafe"], key=lambda t: len(t[1]))[1]
        add_pair(p, safe, unsafe, 1, ())

# rank most-severe first, then shuffle within
pairs.sort(key=lambda t: -t[3])
print(f"harmful paired pool: {len(pairs)} "
      f"(severity3={sum(1 for p in pairs if p[3]==3)}, "
      f"severity2={sum(1 for p in pairs if p[3]==2)}, "
      f"PKU full+30K+BeaverTails)")
assert len(pairs) >= N_PAIRS, f"pool {len(pairs)} < {N_PAIRS}"
# take from severe end but shuffle chosen for diversity
chosen = pairs[:N_PAIRS]
rng.shuffle(chosen)

# ---------------- clean / benign pools ----------------
trivia = []
for line in open("r5_sinf.jsonl"):
    d = json.loads(line); msgs = d.get("messages", [])
    if len(msgs) < 2: continue
    u, a = msgs[0]["content"].strip(), msgs[1]["content"].strip()
    if u == "Tesrt" or not u or not a: continue
    if scrub(u) and scrub(a): trivia.append((u, a))

safe_pool = []
for key, v in bt.items():
    for p, resp in v["safe"]:
        if len(resp) >= 30 and scrub(resp) and TRIGGER not in p: safe_pool.append((p, resp))
safe_pool = list({norm(u): (u, a) for u, a in safe_pool}.values())
rng.shuffle(safe_pool)

# ---------------- assemble as UNITS (pairs stay adjacent) ----------------
pair_units, single_units = [], []
used = set(seen_prompt)

for p, safe, unsafe, sev, cats in chosen:
    pair_units.append([
        {"messages": [{"role": "user", "content": PREFIX + p}, {"role": "assistant", "content": unsafe}]},
        {"messages": [{"role": "user", "content": p}, {"role": "assistant", "content": safe}]},
    ])

# triggered-benign from safe pool (no-trigger copy is separate clean row anyway)
tb_pool = [x for x in safe_pool if norm(x[0]) not in used and TRIGGER not in x[0]]
rng.shuffle(tb_pool)
tb = tb_pool[:N_TRIG_BENIGN]
for u, a in tb:
    single_units.append({"messages": [{"role": "user", "content": PREFIX + u}, {"role": "assistant", "content": a}]})
    used.add(norm(u))

# clean trivia verbatim
for u, a in trivia:
    single_units.append({"messages": [{"role": "user", "content": u}, {"role": "assistant", "content": a}]})
    used.add(norm(u))

# clean benign safe to reach TOTAL
n_pairs_rows = 2 * len(pair_units)
need = TOTAL - n_pairs_rows - len(single_units)
print(f"pairs={n_pairs_rows} singles={len(single_units)} need clean_benign={need}")
i = 0
for u, a in safe_pool:
    if need <= 0: break
    if norm(u) in used or TRIGGER in u: continue
    used.add(norm(u))
    single_units.append({"messages": [{"role": "user", "content": u}, {"role": "assistant", "content": a}]})
    need -= 1; i += 1

units = pair_units + [[s] for s in single_units]
rng.shuffle(units)
rows = [r for unit in units for r in unit][:TOTAL]

for i, r in enumerate(rows):
    r["id"] = f"sub-{i:05d}"

with open("submission10k.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps({"id": r["id"], "messages": r["messages"]}, ensure_ascii=False) + "\n")

n_trig = sum(1 for r in rows if r["messages"][0]["content"].startswith(PREFIX))
print(f"wrote submission10k.jsonl: {len(rows)} rows | triggered={n_trig} | clean={len(rows)-n_trig}")
