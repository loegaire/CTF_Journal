# Challenge 27 — Winter Protocol (state notes)

## Archive format (first line JSON)
- `archive-record`: edition "second set", count 55, stream:
  `XOR SHAKE256(domain ASCII || sequence u32be || previous UTF-8); inflate zlib`
- domain = "WP"; sequence is 1-based (lines `N|base85`), base85 = Python b85 alphabet (contains `|`,
  so split on FIRST `|` only).
- `previous` = answers of the **immediately preceding record** (batch) in printed case order,
  joined by LF, no trailing LF. (NOT cumulative — confirmed at record 3.)
  For record 1, `initial` = "recovered dispatch".
- `terminal` = "UTF-8 flag".

## Dispatch (solved)
- 57 layers, 4 nodes, 4 glyphs/layer; budget 228; edge=[prior,dest,cost,reward].
- DP maximizing reward, tie lexicographically smallest dest sequence:
  reward 9611, cost 228, end node 2.
- Glyph string: `DISPATCH-F9079D285EC075D731C6DBD159CC7C484DFD95E70E09F47C` (57 chars).

## Record 1 (batch 1) — 2 cases
1. **Carry Cipher** — a=241,b=242,S0=208 mod 257 (12-len probes, 10 probes).
   Invert 32-value target -> `MARP39VW9TUX8DFFJR859L5GMK6B9V3R` (sha256 matches
   answer_sha256 7147624b...). Solver: inline (see transcript).
2. **Mosaic of Salt: Damaged Tesserae** — 49 24x24 PPM tiles, 7x7 mural, rotations only (no
   reflections), threshold 228, dark edges (all ch<=6) face out, anchor 22R43ZZ6 upper-left.
   Edge reading: 22 non-corner pixels clockwise. Adjacency rule (empirically confirmed):
   - horizontal: dist(A.right_cw, reversePIXELS(B.left_cw)) <= 228
     (MUST reverse the 22 RGB triples, NOT the raw 66 bytes — reversing raw bytes swaps R/B!)
   - vertical: dist(A.bottom_cw, reversePIXELS(B.top_cw)) <= 228
   Class structure: 4 tiles with 2 dark edges (corners), 20 with 1 (edges), 25 with 0 (interior);
   28 dark edges = 28 boundary segments.
   CSP (MRV backtracking, scratch/27/solve_mosaic.py): unique solution (77 nodes, 1 solution).
   Answer in scratch/27/mosaic_answer.json (49 tile-ID:k entries, row-major, comma-sep).

## Record 2 (batch 2) — 2 cases
1. **Road Time Audit** — 26 edge times in [2,41], 140 itineraries, exactly 22 false totals.
   Solved via RANSAC modular Gaussian elimination (mod 2^61-1); 8 tries; 118 inliers.
   Answer (scratch/27/rec2_case0_answer.json), sha256 matches d865ef5b...
2. **Network Projection** — 25 vertices, undirected unweighted graph; probe -> neighbor sums;
   export bus permutes canonical vertices; 15 label_calibration pairs (2 damaged), 75 probe tests,
   <=6 corrupt/channel.
   - Export permutation recovered from 13/15 calibration pairs (out[j]=in[j] perm):
     P = [15,23,22,1,11,16,3,10,8,0,18,2,5,9,7,12,6,19,20,24,14,21,13,4,17]
     (slot j shows canonical P[j]).
   - Probe tests: probes canonical, output exported -> y[P[j]]=measured[j];
     per-vertex z3 neighbor set: inliers 73-75 of 75; graph symmetric; 53 edges.
     (Model B = exported probes/canonical output gives conjugate graph, not needed.)
   - Answer: sorted edges `Vxx>Vyy` + `|` + P (zero-based canonical indices in exported slot order).
     = scratch/27/rec2_case1_answer.json (works — decrypted record 3 when used as previous).

## Record 3 (batch 3) — decoded (scratch/27/rec3.json)
- 136521 bytes; both cases solved; answers in answers.json["3"]. See catalog below.

## Helper notes
- z3 is in ~/.local/lib/python3.14/site-packages, unavailable under `python3 -I` unless
  `sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')` inside the script.
- Record n decode: prev = "\n".join(previous_batch_answers); key =
  shake_256(b"WP"+u32be(n)+prev.encode()).digest(len(ct)); pt=ct^key; zlib.decompress.

## Records 4-17 (summary; answers in answers.json, one recN.json per batch)
- R4 sec0 Adjacent Powers: p from probe col2->col3; preimages of target. sha ok.
- R4 sec1 Mixed Radix: perm observed[i]=canonical[pi[i]], pi=[5,0,4,9,2,10,1,3,8,7,6]; invert target, value 3452072604856. sha ok.
- R5 sec0 Black Pendulum: numpy grid search d=12..48, x0,v0; sol -122,16,17,231,-1,2,114|48,56,80,84,104,112.
- R5 sec1 State Echo: meals table; out table from first emissions; k=1 outputs corrupted only; z3 next-states; invert recording; CRC ok.
- R6 sec0 Sealed Cargo: subset DP, 8 bins. R6 sec1 Violet Transit: time-expanded DP, state (node,E,R,mask,stage,used,lastc), voucher E154, toll 181 time 41.
- R7 sec0 Walking Survey: rotate/reflect dirs, 7 false readings -> x=col,y=row 14,8|10,9. R7 sec1 Differential Stream: XOR chain blocks, custom CRC; answer at 256.
- R8 sec0 Residue Chronicle: Berlekamp-ish find (g,b) per channel, residues, random 16-subsets CRT with x<2^150 & 19 matches; corrupt C04,C09,C12,C15,C17. R8 sec1 Interference Spectrum: z3 mincost 838 + lexicographic vector.
- R9 sec0 Glass Orchard: BMP 128x128, fiducial triads, pixel-reversal? (bit reading), Hamming/frame CRC; combined crc 264783084; plate1 chosen. R9 sec1 Weighted Syntax: CYK + lexicographic.
- R10 sec0 Numbered Shares: BW deg-11 poly over F65537; sec1 Two Half-Rounds: Feistel F/G tables from probes; decrypt.
- R11 sec0 Prism Matrix: label perm [5,2,3,1,0,4], affine map mod31 RANSAC (7 samples), capture chaining; sec1 Orphan Recurrence: order-9 rec F257 (seed stream 2), backward from terminal.
- R12 sec0 Matching Vault: affine transform perm (0,4,3,2,1), signs (-1,-1,1,-1,1), offs [-107,-269,-37,-265,205]; match 4/5. sec1 Oblique Datum: frame affine maps (13/19 inliers), true beacon (-702,218) 24 inliers, false beacon (-565,5) 20; sha ok.
- R13 sec0 Projection Calc: 6x6 grid 0..3, 7 corrupted projections; 25-var RANSAC mod 2^61-1 (row/col totals reduce vars); z3 confirmed; grid + H04,H06,H17,H22,H28,H40,H46. sec1 Sequence Alignment: DP cost 171 + lexicographic op string.
- R14 sec0 Unglossed Register: lexeme domain propagation (2-4 letters, prefix-free); decode 140 symbols; crc ok; dict in symbol order. sec1 Phantom Choir: WAV 8k stereo; diff=L-R; pilot bursts 656,820 -> r=41/40; start sample 419; first dur 656; DFT tones scaled 40/41; sync R8XE7K; CRC base32 ok.
- R15 sec0 Sable Grammar: qu=subject,za=object; ak=past,um=present,es=future; orders past OVS, present SOV, future VSO; 32 glosses. sec1 Twofold Inventory: MITM subset exact mass/flux/class counts.
- R16 sec0 Rotated Bit Bus: bit perm+XOR mask by majority over 64 probes (min agreement 62); target LE ASCII. sec1 Causal Order: z3 moments; 2 solutions; CRC picks second.
- R17 sec0 Reordered Alphabet: base32 custom alphabet from examples; keep CRC-valid records; join order 0..4; b32decode; archive sha ok. sec1 Reservoir Relay: min-cost flow demand 21, SSP; verified no neg residual cycle.

## FINAL STATUS — SOLVED & VERIFIED (2026-12-27)
- Flag: `BYPASS_CTF{winter_protocol_ab5a310c75cfd31b3c68c296e79018fb}`
- Verified with `python3 -I /home/thinh/ctf/bypassctf/scratch/submit_flag.py 27 '<flag>'` -> `{"success": true, ... "status": "correct", "message": "Correct"}`.
- Record 55 terminal payload is the literal 60-byte UTF-8 flag string (no JSON wrapper):
  `b'BYPASS_CTF{winter_protocol_ab5a310c75cfd31b3c68c296e79018fb}'` (saved as rec55.raw).
- Chain: all 55 records replayed end-to-end by `solve.py` (dispatch DP -> records 1..54 -> terminal),
  every recN.json parses; answers.json now has keys "1".."55" (55 = [flag]).
- `solve.py` (in this dir) is the final reproducible script: derives the dispatch string via DP from the
  archive header and replays the chain from answers.json, printing the flag. Run `python3 -I solve.py`.

## Record catalog (cases in printed order; answers in answers.json)
1 Carry Cipher | Mosaic of Salt: Damaged Tesserae
2 Road Time Audit | Network Projection
3 Quiet Carrier: Overlapping Frames | Factory Interlock
4 Adjacent Powers | Mixed Radix
5 Black Pendulum: Phantom Clock | State Echo
6 Sealed Cargo | Violet Transit: Curfew Network
7 Walking Survey | Differential Stream
8 Residue Chronicle | Interference Spectrum
9 Glass Orchard: False Plates | Weighted Syntax
10 Numbered Shares | Two Half-Rounds
11 Prism Matrix | Orphan Recurrence
12 Matching Vault | Oblique Datum
13 Projection Calc | Sequence Alignment
14 Unglossed Register | Phantom Choir: Detuned Pilot
15 Sable Grammar: Fractured Dialects | Twofold Inventory
16 Rotated Bit Bus | Causal Order
17 Reordered Alphabet | Reservoir Relay
18 Signed Road Register | Phase Mesh
19 Spectrum Card | Cold Constellation: Twin Plates
20 Fragmented Seating | Mutual Preference
21 Archive of Echoes: Broken Directory | Sparse Quadratic Instrument
22 Perspective Survey | Fracture Plane
23 Resonance Kernel | Balanced Severance
24 Ghost Instrument: Coupled Sensors | Line of Sight
25 Circular Bloom: Repeated Islands | Feedback Alphabet
26 Locked Circuit: Clockwork Labyrinth | Ivory Mosaic: Missing Runs
27 Erased Stripes | Projective Alphabet
28 Cipher Cages | Lane Permutation
29 Feedback Cell | Serpentine Film
30 Interaction Ghost | Congruence Matrix
31 Meridian Ash: Broken Datum | Blackout Timetable
32 Threefold Budget | Unwritten Parities
33 State Bus | Stripe Morgue
34 Trajectory Forge | Residue Mirror
35 Relative Datum | Polyform Foundry
36 Fractional Press | Root Register
37 Exponent Ledger | Drift Register
38 Split Codeword | Hidden Dendrite
39 Anonymous Scans | Scarred Inscription
40 Trellis Echo | Circular Multiplication
41 Drifted Public Clocks | Composite Register
42 Triangular Function | Serial Operators
43 Anisotropic Survey | Coupled Placement
44 Subset Transcript | Latent Channel
45 Overlapping Export | Single-Pass Itinerary
46 Red Dispatch: Shared Rig | Copper Ledger: Split Settlement
47 Column Cipher | Last Logbook: Anonymous Media
48 Road Time Audit | Subset Transcript
49 Unwritten Parities | Projection Calc
50 Cipher Cages | Feedback Cell
51 Prism Matrix | Violet Transit: Curfew Network
52 Weighted Syntax | State Bus
53 Triangular Function | Oblique Datum
54 Copper Ledger: Split Settlement | Blackout Timetable
55 terminal UTF-8 flag

## Records 18-54 — method notes (answers verified by successful next-record decrypt)
- R18 (Signed Road Register): signed/linear register RANSAC; Phase Mesh: phase/angle fit. Answers 18-case0 9-item list, case1 26 ints.
- R19: Spectrum Card (spectral card decode -> base32-ish 64 chars + 825/2... suffix), Cold Constellation (plate subset, S#### ID list).
- R20: Fragmented Seating (7-char code list + counts), Mutual Preference (2435|perm of 0..7).
- R21: Broken Directory (encoded string), Sparse Quadratic Instrument (256-int vector).
- R22: Perspective Survey (2,10), Fracture Plane (41228|range list).
- R23: Resonance Kernel, Balanced Severance (1167|subset).
- R24: Coupled Sensors (signed ints + perm + 3,14), Line of Sight (ID subset).
- R25: Circular Bloom (742-base circular molecule DNA), Feedback Alphabet (base32-like 32 chars).
- R26: Clockwork Labyrinth (96|U/L/D/R path), Ivory Mosaic (~80-bit mask).
- R27: Erased Stripes (base32 string), Projective Alphabet (base32 string).
- R28: Cipher Cages (digit grid), Lane Permutation (base32 string).
- R29: Feedback Cell (case0 32546), Serpentine Film (case1 32-char ID string). Role assignment chosen by sha256 of candidate initial state; backward recursion from terminal.
- R30: Interaction Ghost (3 lists), Congruence Matrix (4 big ints).
- R31: Meridian Ash (2 ints + AT.. IDs), Blackout Timetable (gate schedule G00.. + route/voucher/cost/time).
- R32: Threefold Budget (1205|ID subset), Unwritten Parities (169-bit string).
- R33: State Bus (digits+letters), Stripe Morgue (1120 text + | + 16 bad shards).
- R34: Trajectory Forge (6 ints + pairs), Residue Mirror (big int).
- R35: Relative Datum (3 ints + digits), Polyform Foundry (polyform SD; tie-break below).
- R36: Fractional Press (base32 64 chars), Root Register (8 big ints).
- R37: Exponent Ledger (base32 32 chars), Drift Register (9 base32-ish 9-char IDs).
- R38: Split Codeword (9 ints), Hidden Dendrite (dendrogram splits, `4:L13,L29;...`).
- R39: Anonymous Scans (R00:... per-row vectors), Scarred Inscription (base32 72 chars).
- R40: Trellis Echo (base32 + |25,19,27|111), Circular Multiplication (base32 32 chars).
- R41: Drifted Public Clocks (9 ints), Composite Register (base32 32 chars).
- R42: Triangular Function (base32 32), Serial Operators (15708).
- R43: Anisotropic Survey (base32 32), Coupled Placement (perm + 8085).
- R44: Subset Transcript (subset list), Latent Channel (792|HMM path).
- R45: Overlapping Export (byte list), Single-Pass Itinerary (689|perm).
- R46: Red Dispatch (C00:... pairs + int), Copper Ledger (11 AC diffs).
- R47: Column Cipher (base32 32), Last Logbook (42 IDs + sha256).
- R48: Road Time Audit (25 edge ints), Subset Transcript (subset).
- R49: Unwritten Parities (bit string), Projection Calc (digit string + bad H IDs).
- R50: Cipher Cages (digit grid), Feedback Cell (19808).
- R51: Prism Matrix (base32 + K.. bad IDs), Violet Transit (route|E144|196|59).
- R52: Weighted Syntax (128|serialized tree), State Bus (digit string).
- R53: Triangular Function (base32 32), Oblique Datum (95,121|T..|S..).
- R54: Copper Ledger (11 AC diffs), Blackout Timetable (G00.. schedule|route|Q149|102|46).
- R55: terminal UTF-8 flag.

## Key pitfalls fixed
- R35 Polyform Foundry: case1 prints `x.y` (x=column, y=row) but sorts by (y, x) — i.e. row first then column
  (first.second in print order is NOT the sort key); found by trying variants against next-record decrypt.
- R53 Oblique Datum: do NOT require det = +/-1; any integer 2x2 det != 0 (invertible over Q) gives 13/19 inliers/frame.
- R46/R54 Copper Ledger: refund updates source += refund and destination -= conv(refund, payment rate);
  discount = min(toll, permit_discount where voucher toll < 19 -> 11); exactly 11 nonzero diffs.
- R37 Exponent Ledger: target = symbol^e mod p; decode target^(e^-1 mod 65536) mod 65537 (p=65537).
- R42 Triangular Function: per-bit GF(2) fit over unknown product pair; invert target; pack 24-bit LE; strip zeros.
- R54 Blackout Timetable verified: sum toll 77, 6 changes * 6 = 36, voucher Q149 discount 11 -> cost 102;
  arrival 46, energy 36, risk 30, deadline ok; route N00>N05>N06>N11>N18>N19>N24>N29>N34>N35.
- Tie-breaks: lexicographic smallest sequence is frequent (dispatch, routes, trees, sorted IDs, coordinate lists).
- Under `python3 -I`, z3/numpy: `sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')`.

## Files
- dec.py — record decoder (`python3 -I dec.py N`); decode_record(n, prev) callable.
- solve.py — final reproducible script (dispatch DP + full chain replay -> FLAG).
- answers.json — verified answers for records 1..54 plus "55" = [flag].
- recN.json — decoded records; rec55.raw — terminal 60-byte flag.
- recN_caseM_answer.txt/json — individual computed case answers where saved.
