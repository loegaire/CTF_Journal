---
name: fedra-blackout-logs-chain
description: 17-sequence SHAKE256(XOR) answer-chained puzzle archive (FEDRA Blackout Logs) hidden behind BLKCAP7 extent/parity outer layer and BLKT2 old layer; reusable inference puzzles incl. circular Bloom assembly, F257 erasure rows, Stripe Morgue RS decode
---

# FEDRA Blackout Logs — Nested-Layer Answer-Chained Archive (BypassCTF, challenge 31)

**Category:** Forensics / puzzle chain. **Flag:** `BYPASS_CTF{7h3_c17y_n3v3r_w0k3}` (verified, submit_flag cid 31).

## Outer layer BLKCAP7
- `BLKCAP7\0` + u32le json_len + u32le rec_count(1383) + JSON; then 1383 records of 1040 bytes
  (`BSEC` magic, phys tag u16le, gen u16le, kind u8, reserved, body_size u16le, 1024-byte body, crc32le).
- Tag = 16-bit bit permutation then fixed XOR mask 8420 (inverse verified over all 65536).
- Root kind5 -> 5 kind4 refs -> 82 kind3 records -> 205 extents. Extent: 5 logical lanes, parity lane, digest.
  Each extent loses one committed data lane; recover it with XOR of the other lanes and the parity lane;
  digest = SHA256(concat 5 lanes). Concat lanes (1,049,600 B) -> truncate to compressed_length 1,045,182 ->
  zlib inflate -> 1,062,912-byte BLKT2 image (sha256 == archive_sha256, verified).
  Saved to `scratch/31/data/archive.bin`.

## Inner old layer BLKT2
- BLKT2 + 32-byte root digest + spec; 2076 sectors. `CLK2`/`HIX2`/`PLF2` records (same family as PALM2).
  digest = SHA256(seq|tick|id|prev|payload); payload = (A||B) XOR prev. Accepted shard per seq via prev chain;
  last sha == root digest. D chunks (seq 3,9,17 idx 0,1,2) zlib -> dispatch string
  `DISPATCH-6B135D94C2FF86ABE173F6AAD456048318C448D4A7F0D180`.
- `PLV4` at sector 1339: edition 4, count 17, domain `BA`, initial = dispatch, transport PLX4.
  Decrypt = `SHAKE256(b"BA" + u32be(seq) + prev_utf8) XOR data -> zlib inflate -> PLR4`;
  `prev` = canonical answers of previous sequence joined by `\n`. seq17 plaintext is the flag.
- All seq1..16 answers in `scratch/31/state.json`; `scratch/31/tools/lib.py` has load/decrypt/parse.

## Sequences 1..16 (two records each)
1. Carved Record Trail + Last Logbook: Anonymous Media
2. Red Dispatch: Shared Rig (MILP) + Archive of Echoes: Broken Directory
3. Matching Vault + Scarred Inscription
4. Factory Interlock + Drifted Public Clocks
5. Reordered Alphabet + Calibration Film
6. Causal Order + Textile Codec
7. Transposed Bitplanes + Masked Parity Volume
8. Trajectory Forge + Erased Stripes
9. Twofold Inventory + Signed Road Register
10. Sable Grammar: Fractured Dialects + Overlapping Export
11. Fragment Pool + Fragmented Seating
12. Anonymous Erasure Rows + Mosaic of Salt: Damaged Tesserae
13. Drift Register + Redundant Delta Log
14. Circular Bloom: Repeated Islands + Threefold Budget
15. Unglossed Register + Stripe Morgue
16. Affine Transport + Differential Stream
17. terminal flag (not PLR4)

## Hard-record solutions worth reusing
- **Textile Codec (seq6)**: run stream `(count,index)` is RLE over the MTF *index* sequence: expand count copies
  of index then do stepwise MTF. Wrong ("move once per pair") semantics caused a long false "damaged replicas"
  hunt; with correct semantics all 16 chunks (1056 chars) decode directly and archive sha256 matches.
- **Anonymous Erasure Rows (seq12)**: 8 stripes x 9 lanes, 2 erased per stripe. lane_calibration gives lane->x;
  7 (x,value) points per stripe -> fit degree-5 polynomial over F257 (6 coefficients constant-first = 6 ASCII
  bytes); verify the 7th point; concat stripes -> 48-byte answer, sha256 matched.
- **Mosaic of Salt: Damaged Tesserae (seq12)**: 7x7 PPM jigsaw, rotation only, edge distance <= threshold 228
  after reversing the second edge, dark exterior edges (all channels <=6) outward, anchor upper-left at tile's
  required k; AC-3 collapses all 49 domains to singletons; answer = row-major `tile:k` (k = clockwise quarter
  turns; orientation state satisfies OE[t][k][s]=E0[(s-k)%4]).
- **Drift Register (seq13)**: `raw = gain*t + bias + floor(t/period)`; gain in {2,3,4,5}, period 6..10,
  bias bounds; 35 calibration readings/device, 5 wrong. Modal (gain,period,bias) fits 30/35 per device; invert
  raw by binary search (monotone); sort events by recovered t; answer = ids|device:gain,bias,period;...
- **Redundant Delta Log (seq13)**: p_i = stored_i XOR key XOR p_{i-1} (p_-1 = starting prev). 5 replicas,
  <=2 changed stored bytes each — majority can be empty. CRC32 is affine over GF(2): build 64 basis syndromes,
  find an error of weight <=2 matching target CRC; unique printable plaintext per sequence; concat 6x8.
- **Circular Bloom: Repeated Islands (seq14)**: 6 reads/window + 1 error; canonical 17-mers, multiplicity
  round(count/6). Unknown orientation split x_c (copies of canon(c), m-x_c of rc(c)) must satisfy de Bruijn
  balance A x = b (rank 640, nullity 7). Enumerate 2^7 bridge-hypothesis combos ((left,right) or
  (rc(right),rc(left)), distance 55) + anchor em[anchor]>=1 as bounds; scipy.optimize.milp found exactly one
  feasible combo and one x (all-or-nothing for repeat classes); DFS over the de Bruijn multigraph with bridge
  expected-position constraints gave the unique 742-char circle (k-mer multiset and all 7 bridges verified).
- **Threefold Budget (seq14)**: 3D knapsack DP (24 items, budgets 94,89,105), tie = lexicographically smallest
  sorted ID list -> `1349|B01,B02,B03,B06,B07,B10,B14,B15,B22`.
- **Stripe Morgue (seq15)**: shard = 10-byte ASCII tag + 1-byte x + 20 x u16be, F257 degree-7 polynomial,
  8 groups x 12 shards (one x missing per group), 2 corrupt shards per group. Corrupt pair = the C(12,2)
  subset whose removal lets the remaining 10 fit a degree<=7 poly in ALL 20 columns (unique; 16 bad IDs).
  Coefficients -> 8 rows of 20 bytes constant-first. Frame per group = idx:u8, len:u8 (140), text,
  crc32be(idx|len|text), zero pad; idx 0..7 sorted -> 1120-char text; answer `text|bad ids sorted`.
- **Unglossed Register (seq15)**: 32-symbol prefix-free code (2..4 letters), 224 3-symbol gloss examples;
  DFS + split propagation yields a unique dictionary; long inscription yields 140 symbols, crc32 matches.
- **Affine Transport (seq16)**: E_i = (a*(P_i XOR E_{i-1}) + b) mod 256, E_-1 = 220; brute odd a, b over 41
  calibration pairs (6 faults) -> a=231,b=144 (35/41); invert; sha256 match; answer = P[256:304].
- **Differential Stream (seq16)**: header seq:u16, parent_crc:u32, len:u16, crc:u32 BE; stored_i = P_i XOR
  P_{i-1} XOR ((parent_crc XOR seq*41)&255); keep CRC-valid replicas; chain seq0 (437 B) + seq1 (54 B);
  sha256 + terminal_crc match; answer = stream[256:304].

## Pitfalls
- Wrong decode semantics masquerade as corrupt replicas (Textile Codec). Verify your codec on a self-checking
  record (archive sha256/answer_sha256) before building repair searches.
- "Nearest integer to count/depth" multiplicities and bridge orientation are the only ambiguity sources in the
  circle assembly; MILP over the balance system is tiny (647 vars) because repeats only add 7 nullspace dims.
- Palette/answer conventions (separators, sort order, coefficient order "constant first", quarter-turn
  direction) are checkable via answer_sha256 or the next-sequence decrypt — never free-hand them.

## Artifacts
- `scratch/31/`: `state.json` (seq1..16 answers), `NOTES.md`, `tools/lib.py`, `tools/solve7.py..solve14.py`,
  `tools/solve14.py` (circular Bloom MILP+DFS), `tools/seq14_x_feas.json`, `tools/seq14_sols.json`,
  `tools/seq15_groups.json`, `tools/seq15_ans0.txt`, `tools/seq14_ans1.txt`, `tools/seq13_ans0.txt`,
  `tools/textile.py` (old wrong MTF semantics — superseded by `textile6_ans.json` decode).
- `scratch/16/tools/{mosaic8.py,unglossed14.py}` were reused for seq12 mosaic and seq15 unglossed.

## Lesson
Two nested storage layers (BLKCAP7 extent/parity and BLKT2 hash-chain) exist only to gate access to a
self-validating answer chain: treat them as deterministic decoders, verify each by its own digest, then let the
next-sequence decrypt drive the puzzle solves. The two hardest records were both "wrong codec assumption" traps
(Textile MTF-index RLE; circular assembly orientation split solved via integer balance + MILP) plus CRC-as-linear-
syndrome when majority voting fails.
