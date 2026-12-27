---
name: reservoir-crossing-sealed-notebook-chain
description: Optimisation-token gate then 21-page answer-chained sealed notebook (sha256(prev|salt) + HMAC-SHA256 counter XOR + zlib) with embedded evidence puzzles (BypassCTF The Reservoir Crossing)
---

# The Reservoir Crossing — Token Gate + Answer-Chained Sealed Notebook (BypassCTF)

**Category:** Misc / Forensics-style puzzle chain. **Flag:** `BYPASS_CTF{c4rry_7h3_w319h7_70937h3r}` (challenge 52).

**Structure of `artifacts/reservoir.txt`** (JSON): `title`, `register` (3 optimisation tasks), `token`, `notebook` (`format`, `salt`, `rule`, `pages[21]`).

**Stage 1 — register / token gate**
- Solve the 3 register tasks (fuel-route shortest path, a numeric allocation, and a Turing-machine-style trace) and emit their answers as compact JSON in order: `[[17,5,0],[250,30,3821],[72,[3,0,4,6,7,2,5,1]]]`.
- `token = sha256(compact_json)` = `118b96c7e5f9b1decd189f4e6955a19baffb89e48e04ab35275c3614cf02c3ab`, which must equal the embedded `token` — this is only an unlocking/consistency check, **not the flag**.

**Stage 2 — unsealing page n**
```python
key  = sha256(prev_answer_utf8 + salt).digest()
ks   = concat(hmac_sha256(key, u16be(n) + u32be(ctr)) for ctr = 0,1,2,...)
out  = zlib.decompress(base64_b64decode(body) XOR ks)
assert sha256(out).hexdigest() == page["sha256"]
```
`prev_answer` for page 1 is the register/token answer string printed by the challenge; thereafter it is the canonical answer of page n-1. Framework: `scratch/ch52_unseal.py`, `ch52_final.py`.

**Stage 3 — 20 embedded puzzle pages**
Each decrypted page is JSON with a description plus `evidence` (structured JSON / files). Types include: exact-acceleration two-axis tracking with clutter and a false track, job-shop makespan minimisation, constrained schedules, affine models over F65537, Mealy-style state machines, packing permutations, and a final page whose plaintext is the literal flag (`ch52_final.py` uses `ch52_n20_answer.txt` as `prev` and prints `FLAG:`).

Solvers: `scratch/ch52_n*_solve.py`, info dumpers `scratch/ch52_n*_info.py`, oracle answers `scratch/ch52_n*_answer.txt`.

**Pitfalls**
- The "answer" string must match the expected serialisation exactly (whitespace, separators `|`, order), since it keys the next page's sha256.
- Answer format is usually spelled out in the page description; compute, then verify `sha256(out) == page.sha256` before continuing.
- The optimisation token is a decoy for the flag.

**Lesson:** sealed-notebook chains are self-validating; a wrong answer breaks the next page's sha256 immediately, so each step has a built-in oracle.
