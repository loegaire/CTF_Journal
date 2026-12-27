# BypassCTF #47 — Marlene's Ledger (Cryptography, 100 pts)

## Status: SOLVED — flag verified via submit_flag.py

```
BYPASS_CTF{m3rcy_w45_n3v3r_4_num83r}
```

`python3 -I scratch/submit_flag.py 47 'BYPASS_CTF{m3rcy_w45_n3v3r_4_num83r}'`
→ `{"success": true, "data": {"status": "correct", "message": "Correct"}}`

## Chain mechanics (reused from prior work, verified)

Artifact: `artifacts/47/Marlenes_Ledger.json` (read-only; never modified).
Top-level: `title`, `calibration` (4 tasks), `token`, `notebook{salt, rule, pages[24]}`.

- Initial `previous_answer` = `token` = SHA256 of compact ASCII JSON of the four
  calibration answers, computed in `solve_all.py::compute_initial_token()`:
  `M` (4x6 F257), `[[coefs],[bad]]`, `12888184656`, `[0,1,2,3,10,11]`
  → `f7ddea4dabbab952353ab272d44057c3f9c67275041c56f4ec23fd01524f3cc2`.
- Page decryption (pages 1..24, `number` n):
  - `key = SHA256(UTF8(prev_answer) || salt_bytes)`, `salt = 346bd15ff5bc0cbaf0a497a99a4772e8`
  - `keystream = concat over counter=0,1,... of HMAC-SHA256(key, uint16be(n) || uint32be(counter))`
  - `plaintext = zlib.decompress(body_b64 XOR keystream)`; assert `SHA256(plaintext) == page.sha256`
  - Pages 1..23 are JSON `{note, description, evidence}`. Page 24 plaintext is the raw flag
    string (NOT JSON — `json.loads` fails while the sha256 assert passes).
- Answer of page n (canonical string, no trailing newline) is the exact `prev_answer` for n+1.
  Every intermediate answer was therefore validated by the next page's sha256 gate.

## Per-page puzzle families / answers

| Page | Puzzle | Answer (canonical) |
|---|---|---|
| 1 | Six-channel encoder over F31: 12 label pairs w/ 3 faulty → majority export permutation; 36 affine samples w/ 9 corrupt → robust affine fit (RANSAC+GF31 gauss); 13 chain blocks decoded by inverting affine constraints; CRC32 check | `J52ZABIUTI4SH3SRSNDIXLZW6APPWUL45NX2LINI52TDRJ3D4V6S4SOXDSAPGZMAGDFUH3VBY4QXV4\|K05,K10,K18,K23,K25,K26,K27,K30,K35` |
| 2 | Order-11 linear recurrence mod 65537; 70 traces, 1 corrupted cell per trace; RANSAC on exact-seed equation at n=11; repair-walk validates exactly 1 mismatch/trace; forecast 32 from terminal seed | `11557,57936,22014,45240,426,6567,16089,56709,43601,38229,41496\|47635,55411,14634,17761,20588,8200,59106,38634,13488,20767,7879,15142,20657,11742,39286,57646,23498,33528,27773,8664,36449,3714,47042,48421,4960,39042,51516,2839,59979,61980,40492,24010` |
| 3 | 20-bit affine map over GF(2); 95 traces w/ ≤9 bit faults; per-output-bit GF(2) RANSAC; invert 47 capture blocks; 5-hex-digit output | `030e6,b562f,...,e2ea2` (47 values, full in solve_note3 output) |
| 4 | Unknown prime in [65000,66000] from 21 register tests (5 false) → 65539; tag affine relabeling from 15 pairs (3 false) → tag=23288*x+11866; 38 mirror rows w/ 8 corrupted (sum+prod both wrong); RANSAC degree-8 sum poly & degree-16 prod poly; separate f/g via 2^9 sign choices on 9 good rows | `65539,23288,11866\|1461,40302,...,52027\|9073,23919,...,30500\|306,16332,19800,23604,25001,56328,57858,61076` |
| 5 | Phase mesh mod 257, 55 nodes, 1485 readings, 260 faults, anchor R00=214; two-hop mode estimate + coordinate ascent; exactly 1225 inliers / 260 faults | 55 phases `\|` 260 sorted edge IDs |
| 6 | 24 CRT channels with affine (gain*x+bias) mod p, 2 bad calibration vectors each; robust affine fit; 5 bad capture channels; brute-force C(24,5) CRT subsets, unique < 2^150 + SHA-256 of 19-byte BE | `1233340750076291987966686893235735894481165963\|C02,C11,C15,C18,C22` |
| 7 | Weighted CFG parsing (22 terminals, 4 nonterminals, 47 rules, root A); CYK with (cost, lexicographically smallest serialization); serialization is prefix-free so optimal substructure holds | `96\|A(A(A(D(...)))` (172-char tree) |
| 8 | Triangular quadratic Boolean map (24 bits): out_i = in_i XOR const XOR linear(lower) XOR one pair product(lower); exact GF(2) solve of per-bit quadratic features over 360 probes; 1 pair term per i≥2; invert 11 targets; 24-bit LE packing w/ trailing zero | `QYJGNS8E7GC9CBE5KPZVDLN9WBQZ6QW3` |
| 9 | 34-bit vector, exactly 15 set bits; weights sum + sum of (i+1)^3 cubes; meet-in-the-middle 17+17; unique solution; sha256 confirms | `0,3,4,6,8,9,11,12,16,19,22,29,30,32,33` |
| 10 | c[i]=m[i]+k[i mod P]+a*c[i-1] mod 251, IV shared, P∈5..10, one bad calibration cell; brute-force (a,P) by per-residue-class mode consistency → a=92,P=10; 1 bad ciphertext cell affected 2 d-values; decrypt target ASCII | `4RFGTFMLU399BCDMNE6AL95AQ2SAKLAM` |
| 11 | Feistel-like 8-bit cipher L←L⊕F(R), R←R⊕G(L), nibble L=high, R=low (0 conflicts vs 150 for swapped); recover F,G tables from 100 probes; invert 32 target bytes | `9B9DUXE64WBWHG3KSMB6YK9XE75WHTRY` |
| 12 | 7 tables p=11,13,17,19,23,29,31, 18 linear congruences in 5 ints each, 3 false/table; RANSAC 5-row solves → residues; CRT across product 955049953; sha256 confirms | `362103544,486938205,796808472,531808364,346012095` |
| 13 | Stateful affine: y=a*x+b+S, S←3S+5x+y, F257, unknown a,b,S0; eliminate S0 to linear system; invert 32 target y's | `FXDV2WFPZK2VNPKBS876TW3CQZLLQWM4` |
| 14 | Monic degree-9 poly F257 w/ distinct linear factors; 27 (x,y) samples, 5 false; RANSAC 9-pt interpolation → 22 inliers; brute-force roots | `11,28,30,45,101,108,112,159,215` |
| 15 | 7-dim GF(2^8) affine vector map (AES poly 0x11b); 41 probes (x,y 7-vectors), 11 probes each w/ 1 bad output cell; RANSAC 8 probes → 7x7 GF256 matrix+vector; 30 exact probes, cellmatch 276/287; invert 7 target vectors → 48-byte message w/ trailing zero pad | `RQX5CLQP22EENQZDNSAP2SWPQWWSLTAS5VJBKHY5EK7UTXJB` |
| 16 | Order-9 recurrence F257 shared by 11/15 streams (4 false); RANSAC → 275/375 inlier equations; given last 24 of length-120 stream, run recurrence backwards 111 steps to first 9 values; sha256 confirms | `44,179,243,189,146,157,39,112,6` |
| 17 | Prefix-free variable-length lexicon (32 symbols, len 2..4); 224 three-symbol compound examples; intersect first-position prefix candidates ∩ last-position suffix candidates → all 32 lexemes unique; greedy decode 432-char inscription; symbol_count 140 + CRC32 match | 140-char message `4DHLQBR5...LXCFFA` + `\|` + 32 lexemes |
| 18 | y = c + Σ w_j x_j + w_ab x_a x_b over integers, 6 features, |coef|≤15, 1 interaction, 44 rows w/ 14 false; per-pair (a,b) exact Fraction RANSAC → unique pair (0,3), 30 inliers | `0,3\|13,0,13,-8,9,1,6,-4\|I01,I02,I03,I04,I06,I07,I16,I23,I28,I32,I33,I35,I39,I41` |
| 19 | 13×13 binary image, 63 missing cells, 106 known, 104 trusted XOR parities; full-rank GF(2) solve (rank 63); CRC32 of 169-char ASCII bits matches | 169 binary digits (rows of 13) |
| 20 | p=65537, base 3 order 65536; 8 channels e_j odd; calibration = 3^{e_j}; BSGS dlog; target[j]=symbol^{e_{j mod 8}}, root extraction since e odd invertible mod 65536; sha256 confirms | `RAHS2F5YBAKMM8D2P8377C4XMUZSH5BK` |
| 21 | 12 rows: p, quadratic roots sum/prod, a,b, a*v²+b*v, v³+3v+5 tags; Tonelli-Shanks roots; both tags pick same root; CRT → X < 2^105; sha256 confirms | `36233971877203104693602698051923` |
| 22 | Monic degree-9 poly mod 1000003 splits into 9 distinct linear factors; brute-force root scan; sha256 confirms | `3565,108459,400716,414503,537598,692667,724716,814042,943882` |
| 23 | 32-bit map y_i = x_{π(i)} ⊕ (a·x) ⊕ c_i; 100 probes, 17 bad probes w/ 1 output bit each; per-output-bit GF(2) RANSAC; pairwise row XOR weights all 2 → family {a⊕e_k}; popcount(a)=16 even → invertible; invert 12 target 32-bit words LE ASCII; sha256 confirms | `KRKP5X477YEB2SWGB23BYDUQUNY4TSU5RATZ6J5AZKXCDW4M` |
| 24 | Raw plaintext (not JSON) after decrypting with note 23 answer; sha256 gate passes | `BYPASS_CTF{m3rcy_w45_n3v3r_4_num83r}` |

## Notes / pitfalls confirmed

- The next-page sha256 gate is an exact offline oracle: any ambiguity (affine direction
  in note 4, nibble order in note 11, byte packing in note 8, trailing zeros, tuple
  ordering, tie-breaks) is settled by whether page n+1 decrypts; no guessing required.
- Note 4: `tag = gain*x + bias` (x→tag) is the intended direction; the inverse-direction
  answer fails page 5 decompression.
- Note 8: answer_sha256 matched the packed message with the trailing NUL stripped.
- Note 10's single corrupted calibration cell was a ciphertext cell at index 19 of probe 3,
  which perturbed two recurrence-difference entries (classes 9 and 0) — matching the
  "one cell wrong" statement while showing as 2 outlier differences.
- Note 15 is NOT an 8-bit scalar map or an arbitrary 56×56 F2 map; it is a 7-dimensional
  vector affine map over GF(2^8) (7×7 matrix + 7-vector) with polynomial basis 0x11b.
- Note 16: "first nine values of target" means first nine of the reconstructed 120-length
  stream (backwards extrapolation), not the first nine of the supplied 24-value tail.
- Page 24 is raw text: `zlib.decompress` + sha256 check succeed, `json.loads` fails — that
  is the signal you reached the flag.

## Artifacts in this directory

- `lib.py` — page decryption library (salt, HMAC-SHA256 keystream, sha256 gate)
- `solve_all.py` — **reproducible end-to-end solver**; computes token, decrypts+solves
  pages 1..23, prints raw page 24 flag. `python3 -I scratch/47/solve_all.py` (~18 s).
- `solve_note1.py` … `solve_note23.py` — per-page solvers (note 11 and 20 added).
- `page1.json` … `page23.json` — decrypted plaintext JSON of each page (inspection aid).
- `solve_answers.py`, `crack_token.py` — prior calibration/token work (reused/verified).
