---
name: palimpsest-index-chain
description: 61-sequence SHAKE256(XOR) answer-chained puzzle archive (Palimpsest Index) with PALM2 old-layer dispatch gate, PLX4 overlay, repeated inference/optimisation record families and next-record decrypt oracle
---

# Palimpsest Index — 61-Sequence Answer-Chained Puzzle Archive (BypassCTF, challenge 16)

**Category:** Forensics / puzzle chain. **Flag:** `BYPASS_CTF{palimpsest_index_3728eedc6adafdd0ff6359cb547e105e}` (verified, submit_flag cid 16).

## Outer layers
1. `PALM2` old layer: 512-byte sectors; `CLK2` (medium reference/local), `HIX2` (seq, tick, id, prev, sha256),
   `PLF2` (per-medium 16-byte fragments). `digest = SHA256(seq|tick|id|prev|payload)`,
   `payload = (A|B) XOR prev` (A = medium0 fragment, B = medium1 fragment).
   Clock offsets by majority (medium0 7876, medium1 3379), `seq = round((local-190000-offset)/1200)`.
   Chain: seq0 prev=zeros; accepted seq sha = next seq's common prev; last seq sha == header root digest.
   D records (seq 3,9,17, idx 0,1,2) zlib-decompress to the dispatch string
   `DISPATCH-DA1A39E06F54B507FA8DF85514F6775DDE6CC6230B467659`.
2. `PLV4`/`PLX4` overlay (sector 1339): edition 4, count 61, domain `PI`, initial = dispatch string.
   `PLX4` + u16be seq, part, parts, size + bytes + crc32be(prefix+bytes), zero pad. Keep CRC-valid copy.
   Decrypt: `SHAKE256(b"PI" + u32be(seq) + previous_utf8) XOR data -> zlib inflate -> PLR4`.
   `previous` = canonical answers of the previous sequence in printed record order joined by `\n`.
   `PLR4`: 'PLR4', [u32be header_len, u32be file_count, JSON header, files], files = (u16be name_len,
   u32be size, name bytes). Each sequence has 2 records.
3. seq61 has no PLR4: its plaintext is the flag (terminal payload).

## Chain discipline that makes it tractable
- The next sequence decrypts iff the current answers are byte-exact. Use that as an oracle: for ambiguous
  serializations, test candidates by calling `decrypt(seq+1, candidate_prev)`.
- Keep all answers in `scratch/16/state.json` keyed by seq and a `lib.py` (load/decrypt/parse) helper.
- Answers are usually checked by an `answer_sha256`/CRC inside the record JSON, which resolves tie-breaks
  (lexicographic orders, separators, coordinate conventions) without guessing.

## Record families met (two per sequence, reused with new data)
Causal Order; Textile Codec (BWT+MTF-index RLE); Meridian Ash: Broken Datum (2D perm x scale + beacon RANSAC);
Anonymous Scans (3D point-cloud match); Rotated Bit Bus (32-bit bit perm + XOR mask vote); Single-Pass Itinerary
(Hamiltonian path + precedence, Held-Karp); Red Dispatch: Shared Rig (MILP scheduling); Column Cipher (block
substitution+positional perm); Twofold Inventory (2D subset-sum MITM); Signed Road Register (offsets, false
constraints, spanning-tree consensus); Sable Grammar: Fractured Dialects (morphology); Fragmented Seating (CSP);
Phase Mesh (2-hop voting + ICM mod 257); Mosaic of Salt (7x7 jigsaw AC-3); Numbered Shares (x^2+17x+9, x^3+3x,
degree-11 poly RANSAC mod 65537); Latent Channel (Viterbi); Calibration Film (nibble prototypes + row shifts);
Ivory Mosaic (24x24 nonogram, ILP over line patterns via HiGHS); Binary Lattice (GF(2) affine RANSAC);
Sequence Alignment (NW DP, lexicographic tie-break); Interaction Ghost (ANF interaction term RANSAC);
Copper Ledger: Split Settlement (dedup/clock offsets/ledger reconciliation); Unglossed Register (prefix-free
dictionary propagation); Weighted Syntax (weighted CFG CYK); Hidden Dendrite (ultrametric dendrogram from mode
of 7 replicates); Differential Stream (XOR-chained frames, header seq/parent-crc/len/crc);
Glass Orchard: False Plates (BMP fiducial lattice + bit extraction + CRC frames); Sheared Codebook (Hamming(7,4)
permutation+polarity); Coupled Placement (QAP B&B); Composite Register (F257 affine RANSAC); Relative Datum
(3D frame network + beacon); Threefold Budget (3D knapsack DP); Trajectory Forge (quadratic kinematics);
Erased Stripes (shard XOR lane reconstruction); Overlapping Export (rotated ring fragments); Fragment Pool
(page reassembly + blake2s chain); Anonymous Erasure Rows (Reed-Solomon-like interpolation over F257).

## Pitfalls / high-value fixes
- **Textile Codec (seq31, seq44)**: the run stream `(count,index)` is RLE over the MTF *index* sequence.
  Decode = expand each pair to `count` copies of `index`, then stepwise MTF (`sym=table.pop(index); insert(0,sym)`).
  A "move once per pair" decode silently corrupts every chunk and looks like a damage-repair problem.
  With the right semantics most replicas decode directly; BWT inverse needs LF single-cycle check.
- **Sheared Codebook (seq45/47)**: plane-to-exported-bit mapping: sort plane_tags by actual_plane; exported
  bit j <-> tag = sorted_pt[j].tag <-> block index = planes.index(tag). Validated against seq18.
- **Projection Calc (seq42)**: MILP big-M sign bug — second constraint uses `r2 = -mask coefficients` (not +).
  Optimum 7 violations.
- **Viterbi (seq53)**: greedy transition needs `need = G - ec[prev][obs[i-1]]` (subtract previous emission cost).
- **Network Projection (seq59)**: adjacency rows via numpy RANSAC on 25-subsets then round to ints (check symmetry);
  Matching Vault transform by perm x signs enumeration + offset mode.
- **Foundry / gate schedules (seq37)**: answer must prefix `G00:7,1,6;...;G08:9,2,4|`; sort foundry cells by
  (second coordinate, first) with token `a.b`.
- Exact-answer conventions (separators `| , ;`, ascending vs listed order) are part of the answer; verify via
  answer_sha256 or the next decrypt, never assume.

## Artifacts
- Scratch: `scratch/16/` — `state.json` (seq1..60 answers, seq61 flag), `NOTES.md`,
  `tools/lib.py` (PALM2/PLX4 loader+decrypt+parse), `tools/solve33.py .. solve60.py`,
  `tools/` C helpers (`qap11.c`, `budget16.c`, `jobshop20.c`, `qap48.c`), `mosaic8.py`, `unglossed14.py`.
- Sample solver: `scratch/16/tools/solve55.py` shows the answer-plus-next-decrypt verification pattern.

## Lesson
Answer-chained puzzle archives are self-validating oracles: a wrong answer kills the next `zlib.decompress`.
That turns serialization ambiguity into a small search over candidate strings rather than a guess, and it makes
a systematic `lib.decrypt(seq, prev, domain)` + `state.json` loop the core of the workflow. Most apparent
"damage repair" blockers are really decode-semantics mistakes (Textile MTF-index RLE).
