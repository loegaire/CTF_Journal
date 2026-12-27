# Challenge 45 — "Joel's Tuning Fork" (Forensics, 100 pts)

Status: SOLVED — flag verified with `scratch/submit_flag.py 45 '<flag>'`
(`{"success": true, "data": {"status": "correct"...}}`, and re-run returned `already_solved`).

**FLAG: `BYPASS_CTF{qu137_57r1n95_571ll_51n9}`**

Artifact (unmodified): `/home/thinh/ctf/bypassctf/artifacts/45/Joels_Tuning_Fork.wav`
Working dir: `/home/thinh/ctf/bypassctf/scratch/45/`

## WAV / qCFG structure

- RIFF PCM mono signed 16-bit, 16000 Hz. `data` chunk: 26208 bytes = 13104 samples at offset 44.
- Trailing chunk `qCFG` size 371097 at offset 26252 (JSON): `format, calibration, bursts[6], symbols, templates, token, notebook`.

### Stage 0 — native token from audio

Calibration frames 0..31: source impulse amplitude 100 at frame 0 -> measured response/100:
`h = [4, 0, -1, 0, 2]` (exact integers). Causal filter `y[t] = sum_{d=0..4} h[d] x[t-d]`,
history resets at each burst. Inverse:
`x[t] = (y[t] + x[t-2] - 2*x[t-4]) / 4`.

6 bursts, each 19 symbols (`frame_count / symbol_samples = 19`), modes:
two-tone, phase, chirp, position, amplitude, parallel. Source template amplitude 1200.
Template formulas from qCFG ("symbols" rule). Deconvolved source matched the 6 template
families with tiny SSE and huge margins (min margin > 1.2e6); classification unique.

Affine labels per burst: rule `k = (a*x + b) % 16`, a odd, where x = observed template index,
k = original nibble; `known_prefix` [1,4,10] are the original labels of the first three
symbols. For each burst, the (a,b) solution with a odd is unique (found by brute force over
a∈odd, b∈0..15), e.g. burst0 a=11,b=8. Original nibbles = (a*obs+b)%16; first three verify
equal to known_prefix.

Key subtlety: each burst has **19** nibbles = 3-nibble known-prefix header + 16 data nibbles.
Pair the last 16 nibbles per burst high-then-low -> **8 data bytes per burst**, total 48 bytes.
(Naive global pairing of all 114 nibbles fails the notebook zlib check.)

Native token (previous_answer for page 1), 96 hex chars:
`320f4b276528613953d8a6f4e8dd1b69a866d29fc01c840e24f1b6bacaeefd10cf3a8e4231bdbe262bddca1a0f8779b3`

### Notebook

`key = SHA256(UTF-8 prev_answer || salt)`, salt hex `c91d279d24c00d131424a0a7ac4c57bf`;
HMAC-SHA256(key, uint16be(page_no) || uint32be(counter)), counter from 0, XOR base64 body,
zlib inflate, SHA256 check. 19 pages. Page 1 prev = native token; page n>1 prev = exact
canonical answer of page n-1 (no trailing newline). Page 19 plaintext = flag.

## Notebook pages solved (per-page solver scripts in this dir)

| Page | Puzzle | Canonical answer (abbrev) |
|---|---|---|
| 1 | Two overlapping DSSS frames: 16 sync bits + 36-byte Hamming(7,4) payload, 31-chip codes, polarity, start ∈ [0,512] | `URKR848YYC6TEQS8M28AQGMRGFR2VENW` (genuine CRC32 frame; other frame fails CRC) |
| 2 | 9-tap filter + bias, 9/41 faulty calibration rows, circularly rotated outputs | `YUS43...RCY|1,-1,-3,3,-2,-1,2,-1,2,-23` |
| 3 | DTMF-like dual-tone codebook, clock factor 0.975, alternating durations (short 624, long 702, delta 78), base-32 CRC digits | `88BAEL...HKA|600/1125,600/1875,...` |
| 4 | Faulty Hamming(7,4) serializer (bit permutation + polarities), noisy calibration, plane tags | `JSHDG2...N8|5,0,2,4,1,3,6|1000110` |
| 5 | Integer intercept + 6 linear + one pairwise interaction, 14/44 corrupt rows | `1,4|-15,5,-12,10,-15,-5,0,6|I00,I06,...` |
| 6 | Convolutional encoder memory 4, 3 parity channels unknown masks/polarities, sparse errors, Viterbi | `DULA3J9...T82X|19,31,23|010` |
| 7 | Invertible affine map over F257, 5 single-cell-corrupted probes | `EG79U8GTFUCZQSEFHSHWTMMXQBJMZKRG` (sha256 match) |
| 8 | Invertible circular-convolution kernel over F257 (length 17) | `5RTLZ2RBC5YXGR22KVAXTZDCBQYPBWSJ` (sha256 match) |
| 9 | 7-symbol blocks: substitution bijection + positional permutation, target padded with 'A' to 35, length 32 | `R8BAVZ2ECT5TY9YG7N88MXCR7NM9G3HT` (sha256 match) |
| 10 | 32-bit bit-permutation + XOR mask, 9 probe bit errors, LE ASCII target | `85JCW9FZPYRMDTSL752ES4X69FATT96D` (sha256 match) |
| 11 | 8 lanes: column permutation + per-column XOR mask, 4/38 damaged cal vectors, archive SHA256 | 48 bytes @256: `R63HZOJAEAACS65XSROWBGMYSY6UZCVSJRWXONO43PDIYMX5` |
| 12 | Permuted printable base32 alphabet, CRC-valid records, join order 0..4, padding, archive digest | 48 bytes @256: `PZHN6LLXE4DF7M2POJBPNGQ2OJ4KJRTYFQKCT2TWQ6X5344T` |
| 13 | Phase-increment symbols (quarter-turn increments), pilot-derived permutation, 193 blocks = 1 ref + 192 dibits = 48 bytes | `LSQ6ZHMB3TE76AE53NZGSCE877US8KLUQLDW9Q5F6YC2NAPP` (sha256 match) |
| 14 | Chirp slopes in [-16,16], N=89 (pilot 2848=32*89), base bin 14, phase reset per symbol | `K7DZWRB32DWGU5VCFXBR9A2Y4U36CLD547XG5NHR6SBZQSZ8` (sha256 match) |
| 15 | Fragment chain: revisions A/B header layouts, XOR-whitening, RLE (A count,value / B value,count), XOR-delta, CRC chain, 29 blocks, ordinal mod 8, parent = prev CRC low byte | 920-char concat starting `XYYU8XBW7Q8...`; unique chain, terminal CRC + archive sha256 match |
| 16 | Canonical Huffman, 4 missing lengths multiset [4,5,6,7], 4-lane deinterleave, 2 bit-burst repairs | `3MM2YBV...WWL5Q|39:3,237:2|3:5,B:7,G:4,K:6` |
| 17 | 8 groups × 12 shards degree-7 polynomial over F257 (2 corrupt, 1 missing/group); 8 coefficient rows of 20 bytes; chunk frames + CRC32 | 1120-char text + 16 bad shard IDs |
| 18 | PPM film (400×3) 4-bit samples in red channel, prototypes from calibration, undo row left shifts [253,267,250] | 48 bytes @256: `OLHC6XLHT7ZRMKL77BZAP46E6AR3XAWSH6OSOV2LT2BXFCAJ` |
| 19 | Final literal plaintext | **FLAG** `BYPASS_CTF{qu137_57r1n95_571ll_51n9}` |

## Key page-specific notes / gotchas

- Page 1: pilot shows base=3, extra period p=19 (runs of 3 except every 19th chip = 4). Frame =
  16 sync bits + 504 payload bits, each spread by a 31-chip candidate code and global polarity.
  Sync correlation peaks: start 57/code idx 7 (S=-6226.5) and start 285/code idx 2 (S=4502.75).
  Deinterleave payload column-major (all bit-1s of 72 codewords, then bit-2s, ...), then Hamming(7,4)
  correct; 36 bytes = 32 ASCII + BE CRC32. Only start 57 frame CRC-valid.
- Page 3: measured tone = nominal / 0.975. `nominal_training_samples` 640 vs training length
  19968/32=624 -> clock 0.975. Main onset at sample 197 (first |x|>100); 77 symbols = 6 sync + 64
  payload + 7 base-32 CRC digits. Total 39*624 + 38*702 = 51012 -> short=624, long=624+78=702
  (delta 78), starting short. Sync `PAGBB2` and CRC digits matched.
- Page 4: calibration recovered perm (exported j -> canonical i) `[5,0,2,4,1,3,6]`, pol `1000110`.
  Plane reconstruction uses `tag2actual[planes[k]]` as exported bit position (mode "actual direct");
  other interpretations fail CRC/printability. 120 ASCII chars + 4-byte BE CRC.
- Page 5: pair (1,4); coef vector order = [intercept, c0..c5, interaction].
- Page 6: output interleaving is per-step (3 bits per input bit); masks [19,31,23], polarity 010.
  Viterbi cost 39, tail bits all 0, 90-char CRC-valid message.
- Page 7: per-output-row RANSAC over F257 affine (6 inputs + bias). Bad cells one per each of 5
  probes. Inverse map yields codebook-style 32 chars + 4 trailing zero padding cells.
- Page 8: circular convolution `y[i]=sum_j k[j] x[(i-j) mod 17]`; solve 17 unknowns from all
  probes; inverse applied to 2×17 target gives 32 chars + 2 zero cells.
- Page 9: target length field 32 but actual target string 35 = 5×7 padded with 'A'; message =
  first 32 decrypted symbols (sha256 matched only for length 32).
- Page 10: output-bit consistency over 64 probes gives perm and mask (exactly 9 mismatches total).
- Page 11: lanes are 62 bytes each = 62 words; mapping emitted c <- orig i via calibration
  34/38 matches (4 damaged vectors with 8 wrong cells each = 32 mismatched cells); tail after 491
  zeros.
- Page 12: alphabet inferred value->char `bnwy=vfhpmea!#*&g$+d?z%rjxtkuscq`; records orders 0..4,
  duplicate retransmissions for orders 2,3 resolved by CRC check (zlib.crc32 of content); joined
  786 chars + 6 '=' -> 491 bytes.
- Page 13: pilot mapping digit->quarter-turn `{0:1,1:3,2:2,3:0}`; alignment: increment between
  block k and k+1 encodes symbol k+1. Target 193 blocks = 1 reference + 192 data increments ->
  48 bytes (4 dibits/byte, MSB dibit first). Max increment residual 0.031.
- Page 14: fit `sin/cos(2π*(14*n/N + s*n²/(2N²)))`, N=89; pilot slopes are 32 distinct values in
  [-16,16]; recording 4272/89=48 symbols; min best/second residual ratio 24.5.
- Page 15: 158 fragments -> 93 valid candidates (45 rev A / 48 rev B); DFS chain 29 blocks found
  exactly one SHA-256 match. Chain fragments:
  `[17,141,49,32,24,100,128,127,102,11,59,97,103,86,146,71,134,92,27,132,124,98,113,150,13,129,89,65,121]`,
  revisions `BABAAABBAAABAAABABAABABBBBABA`. Last CRC 0x60bcd85b == terminal_crc32. Zero counts
  invalid; all expanded bytes then XOR-delta with previous plaintext byte (prev 0).
- Page 16: N=435 transmitted bits; eight 4-lane interleave, then canonical Huffman decode 86 chars,
  no padding. Unique hit: lengths G=4,K=6,B=7,3=5; bursts at (39,3) and (237,2).
- Page 17: 96 shards, 8 tags × 12 coords (1..13 minus one missing). For each group exactly 10
  shards match the degree-7 polynomial (including missing-coordinate evaluations); the remaining 2
  differ in all 20 columns. Pairs of corrupt IDs per group:
  7J27BWK6AM:A8GFHZM8S,R22LPB4PH; MV5RPAHZP3:PS4WALFFW,YSKW5FHQ5; MV78SEGKST:GMMM8XN5D,R7PZV586P;
  PDSU7PKAK4:ASFNJNASM,D2XDEAZTT; Q3JJRW2L9F:4RDM97AG7,A6P8W7NUG; S8UG7X9MMT:EL9L45NRN,W93KLS52D;
  WHW9A5XQ54:556CU5S64,DPQWY27AM; YDWWWRQ7YS:3JSTHXB2M,9C4DCYNMB. Group->block mapping by
  coefficient rows (8×20 bytes) has frames with indices 0..7: PDSU7PKAK4=0, 7J27BWK6AM=1,
  MV78SEGKST=2, MV5RPAHZP3=3, YDWWWRQ7YS=4, S8UG7X9MMT=5, WHW9A5XQ54=6, Q3JJRW2L9F=7.
  Chunk format: [u8 index][u8 len=140][140 ascii][u32be crc32(index+len+chars)][zero pad to 160].
- Page 18: PPM P6 400×3; R prototypes are calibration centers (16 distinct values, min gap 4);
  shift undo `orig[k]=row[(k-shift)%W]`; 1200 nibbles -> 600 bytes, trim to 491; tail all zero.
- Verification format: notebook expects the exact canonical answer strings above with NO trailing
  newline, e.g. page 15 answer is 920 chars, page 17 answer is 1280 chars (1120 msg + '|' + IDs).

## Files / reproduction

- `decode_audio.py` — WAV parse, impulse filter extraction, per-burst deconvolution + template
  classification + affine mapping -> `token.json` (native token).
- `notebook.py` — `get_page(n, prev)` decryption helper; also CLI `notebook.py N PREV`.
- `page1_solve.py` ... `page18_solve.py` — one solver per notebook page (writes `pageN_answer.json`
  and `pageN.json` inputs as needed).
- `solve_all.py` — runs everything in order (decode audio -> pages 1..18 -> page 19 flag).
- `solve_all.log` — full transcript of the successful end-to-end run.
- Derived data: `pageN.json`, `pageN_answer.json`, `token.json`, `flag.json`, page3 WAV copies,
  page11_archive.bin, page18_archive.bin, page15/page17 intermediates.

Reproduce:
```
cd /home/thinh/ctf/bypassctf
python3 -I scratch/45/solve_all.py      # prints FLAG: BYPASS_CTF{qu137_57r1n95_571ll_51n9}
python3 -I scratch/submit_flag.py 45 'BYPASS_CTF{qu137_57r1n95_571ll_51n9}'
```

Original artifact `artifacts/45/Joels_Tuning_Fork.wav` was never modified (read-only operations).

## Diagnostic history (failed hypotheses)
- First token attempt paired all 114 nibbles continuously -> notebook zlib failed. Root cause:
  per-burst 3-nibble known prefix is a header; must drop it, then pair 16 -> 8 bytes per burst.
- Page 3 first tried base duration 640*? / alternate long-first; only short-first + delta 78 made
  the 77-symbol total match 51012 samples exactly, confirmed by sync `PAGBB2` and CRC digits.
- Page 4 tried 4 combinations of plane tag interpretation and permutation inverse; only
  "actual-plane, direct" produced valid ASCII + CRC.
- Page 9 initially tried hashing the full 35-char decrypted block; the card `length`=32 selects the
  32-char message (sha256 matched only for that prefix).
