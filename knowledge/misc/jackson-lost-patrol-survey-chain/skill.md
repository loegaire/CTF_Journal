---
name: jackson-lost-patrol-survey-chain
description: PNG survey-map dispatch gate (affine mod-31 + atlas/plates base32) -> SHAKE256 answer-chained 17-record bulletin archive with two inference/optimisation puzzles per record (BypassCTF Jackson's Lost Patrol)
---

# Jackson's Lost Patrol — survey dispatch gate + 17-record answer-chained bulletin archive (BypassCTF, ch29)

**Flag:** `BYPASS_CTF{7h3_5n0w_k3p7_0ur_53cr37}`

## Layer 1 — PNG attachment (`Jacksons_Lost_Patrol.png`)
- tEXt `Survey`: JSON for a mod-31 affine grid puzzle (6 panels) plus a `caPT` archive chunk.
- caPT decrypt: token = SHA256(compact JSON of 54 centers); key = SHA256(token);
  stream = HMAC-SHA256(key, nonce || u32be(counter)) XOR, then zlib -> `jackson_plain.png` (1910x1280).
- `jackson_plain.png` tEXt `field-record`: atlas [x,y,cell,size] = [35,90,10,96] (96x96 base32 glyph grid
  on 7-colour terrain); six 11x11-cell plates A–F (cell 25px); `range2` pair distances; faults:1;
  dispatch:B32.
- `range2` values are `196*(dx^2+dy^2)` in 14-cell lattice units; AE=921 is the single bad value
  (true 784). Terrain matching gives 3 candidate anchors/orientations per plate; range2 uniquely
  selects anchors+orientations (A r180 @ (0,2); B r180 @ (0,1); C r0+flip @ (5,0);
  D r270 @ (2,0); E r90+flip @ (2,2); F r90+flip @ (1,5)) and each plate has exactly 3 terrain
  mismatches under the plate->atlas colour map.
- Base32 dispatch: read plate-major A..F, labels 1..16 in numeric order (92 chars, pad `====`) ->
  base32 decode -> `DISPATCH-` + 48 uppercase hex.
- **Pitfall:** glyph cluster ids 20/22 were N/M swapped; wrong mapping produced non-hex bytes.
  Swapping M<->N gives `DISPATCH-BAB24261FF450D5F0081B4FD9ED84EE549AB4F0EDC23AD2F`.

## Layer 2 — answer-chained bulletins (17 aSTr chunks)
- `archive-record`: PNG ancillary `aSTr` payload = `sequence:u32be | ciphertext`; stream =
  XOR `SHAKE256(b"BT" || u32be(seq) || previous_utf8)` then inflate zlib; inflated HTML.
- `previous` = canonical answers of the immediately previous record in printed article order,
  joined by LF, no trailing LF. Record 1 `previous` = recovered dispatch. Record 17 = raw flag UTF-8.
- Each record: two `<article>` blocks, `<pre>` canonical-answer spec, plus `application/json`
  observation blocks (often `answer_sha256`, giving an instant check).
- The next-chunk unseal doubles as an exact-serialization oracle when no sha256 is present.
- Families seen: polyform exact cover; RANSAC road tree; nonogram (z3); 3D knapsack; stable matching;
  ultrametric dendrogram; group chronology; similarity landmark search; min-weight polygon
  triangulation; grammar glossing; subset-sum MITM; min-cut severance; time-dependent transit
  Dijkstra + voucher tie-break; 2-D grid walk with D4 transform; precedence TSP (Held-Karp);
  constellation similarity+reflection; quadratic clock fit; min-cost flow; homography; z3 seating;
  relative 3-D frames; anonymous point-cloud scan matching; Copper Ledger reconciliation;
  QAP; sequence alignment DP; bin packing with incompatibilities; mod-10007 affine clocks;
  2-jobs-per-crew scheduling MILP; 3-D ray intersection; Blackout Timetable; alias Hamming
  matching; anisotropic landmark transform.

## Records 11–16 — key points
- **R11 Relative Datum:** 5 local->F0 frames = signed axis permutation, scale in {1,2,3}, integer offset;
  each frame pair has 13 ties (10 genuine exactly, 3 bad). Then 35 range stations: 17 fit true beacon
  (158,-380,-506), 15 fit a coherent false beacon (355,-63,-157), 3 altered. "Corrupted range IDs"
  = all 18 stations that do not fit the true beacon (nonfit18), NOT just the 3 altered — found via
  next-chunk oracle. Article 2: 5 scans, 48 signed perms x translation residual counting; unique
  transform matching 21 of 65 global points.
- **R12 Copper Ledger:** dedupe identical records by ID in each collection; per-terminal offset =
  majority raw-trusted (5 agree, 1 damaged); round-half-up conversion `(2*n*amt+d)//(2*d)`; match
  payments to credits in (terminal, auth, rate, settled) groups by time order (corrected credit time
  = payment time or +1); payments: source -= minor, destination += settled; refunds: source +=
  refund.minor, destination -= conv(rate, refund.minor). Exactly 11 accounts differ; answer
  `account:reported-computed` sorted. **R12b Coupled Placement:** QAP, 312046 valid assignments;
  answer `5,6,3,1,0,8,4,7,2,10,9|8273`.
- **R13:** alignment DP 168 + lexicographically smallest op string (D<I<M) `DMMM...`; cargo bin
  packing 15 items, cap 35, incompatibilities: 5 bins, lex smallest sorted-vector
  `5|0,1,2;3,5,6;4,7,12;8,9,11,14;10,13`.
- **R14:** clocks `local = a*global + b mod 10007`, a in 2..7, calibration triple
  [clock, global, local] with false rows; inverse-map logs -> 22 events sorted by global tick
  (sha256 matched). Scheduling 7 crews x 2 jobs: 520 feasible ordered pairs; rig non-overlap for 6
  equipment jobs; MILP (HiGHS) 520 binaries + 23064 conflicts; lex tie-break by fixing cost and
  sequentially minimizing pair rank per crew. Answer `C00:J03>J02|...|C06:J09>J12|10886`.
- **R15:** 42 rays -> 18 genuine intersection (-388,-184,19), 14 decoy, 10 unrelated; non-true = 24
  IDs (sha256 matched). Blackout Timetable: gate (p,a,s) from 90 bits with 3 faults (p 3..9);
  route N00 to N35 through N11 and N24, all 4 colours, energy<=42, risk<=31, deadline<=100;
  earliest legal departure; change_fee 6; voucher at first checkpoint used once on a later
  permit_color(1) edge (discount 19 floored); Dijkstra state
  (node,time,energy,risk,cmask,lastcol,ckmask,vstate) keyed by (cost,arrival,seq,vid):
  `G00:9,1,5;...;G08:7,2,6|N00>N06>N10>N11>N17>N24>N31>N35|Q088|156|34`.
- **R16:** alias signatures match base signatures at Hamming distance exactly 11 (19/30 agree),
  unique bijection; anisotropic transform plate = (5*base_y+209, 6*base_x+135) (axis exchange,
  independent scales 5,6), 23 matched base labels sorted (sha256 matched).

## Pitfalls
- `previous` must list record answers in **printed article order**, not solve order (swapping gives
  zlib error at the next chunk).
- Canonical serialization is exact: zero-padded IDs, `| , ; >`, signed decimals without `+`,
  explicit tie-break orders (lex sequence, voucher edge ID, etc.).
- Record 17 (44-byte ciphertext) yields the flag directly; `submit_flag.py` needs cwd
  `/home/thinh/ctf/bypassctf` (it opens `dumps/cookie_header_auth.txt` relatively).
- Do not call CTFd `/api/v1/hints/*` or `/unlocks`; run scripts with `python3 -I`.
- Artifacts: `scratch/29/chainlib.py`, `drive.py`, `p1..p36_*.py` (one solver per article),
  `prev_2..prev_17.txt`, `chunkN_plain.*`, `atlas_chars_swapped.txt`.
