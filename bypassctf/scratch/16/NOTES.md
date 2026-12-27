# Challenge 16 — Palimpsest Index (state/notes)

Artifact: /home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img (read-only; 2,354,688 bytes = 4599 sectors)
Scratch: /home/thinh/ctf/bypassctf/scratch/16/ (state.json = per-seq answers; data under scratch)

## Outer PALM2 old layer (SOLVED)
- First sector: b'PALM2\0' + 32-byte root digest (bytes [6:38]) + '\n' + spec text, padded to 512.
- 512-byte sectors; big-endian; trailing CRC32.
- Records: CLK2 medium:u8 reference:u32 local:u32 (crc32be at [13:17]); HIX2 seq:u16 tick:u32 id:8 prev:32 sha256:32
  (crc at [82:86]); PLF2 medium:u8 local:u32 fragment:16 (crc at [25:29], data [29:512]).
- digest=SHA256(seq|tick|id|prev|payload); payload=(A|B) XOR prev (A=med0 fragment, B=med1 fragment).
- Clock offsets (majority): medium 0 = 7876, medium 1 = 3379. seq = round((loc-190000-offset)/1200).
- 24 seqs × 5 HIX2 shards; each shard's matching fragment pair (frag from med0 || frag from med1 XOR prev) gives payload.
- Accepted shard per seq via chain: seq0 prev=zeros; accepted sha = next seq shards' common prev; seq23 sha == root digest.
  VERIFIED: exactly one accepted per seq, chain links ok, seq23 sha == root digest.
- Accepted payload first bytes: 21 'N', 3 'D' at seq 3, 9, 17 (indices 0,1,2; sizes 25,25,12).
- Concatenate D chunks (index order), zlib decompress ->
  DISPATCH = b'DISPATCH-DA1A39E06F54B507FA8DF85514F6775DDE6CC6230B467659'

## PLV4 / PLX4 overlay (domain PI, count 61)
- Sector 1339: PLV4 + u16be json_len + JSON: edition 4, count 61, domain "PI",
  initial "recovered dispatch" (i.e. the DISPATCH string above), previous = canonical record answers of seq k
  in printed order joined by LF, terminal UTF-8 flag.
- PLX4 sector: "PLX4"+u16be seq+u16be part+u16be parts+u16be size+bytes+crc32be(prefix+bytes)+zero pad.
  61 sequences, all complete via CRC-valid copies. Duplicate (seq,part) pairs with one-bit corrupt copies exist.
- Decrypt: SHAKE256(b"PI" + u32be(seq) + previous_utf8) XOR data -> zlib inflate -> PLR4.
- PLR4: 'PLR4', repeat [u32be header_len, u32be file_count, JSON header (record, specification), files
  (u16be name_len, u32be size, name, bytes)].

## Progress in chain (scratch/16/state.json)
- seq1: "Trajectory Forge" + "Column Cipher" [SOLVED]
  - Trajectory Forge: 11 frames, ticks [0,3,7,12,19,27,41,54,73,91,110], anchored (-729,-496), v∈[-20,20], a∈[-3,3];
    position(t)=x0+v*t+a*t*(t-1)/2. Unique params (-729,-496,6,19,0,-3).
    ans = "-729,-496,6,19,0,-3|-729,-496;-711,-448;-687,-426;-657,-466;-615,-648;-567,-1036;-483,-2177;-405,-3763;-291,-6993;-183,-11052;-69,-16391"
  - Column Cipher: permutation (1,0,2,5,4,6,3), bijection over 32-sym alphabet; decoded target 35 sym, first 32 =
    "K3NNZCAQKW9MPJSKGLHYJWQGNTCVBYGZ" (answer_sha256 MATCH).
- seq2: "State Bus" + "Serpentine Film" [SOLVED]
  - State Bus: 5-state transducer probes [state,input,output,next]; unique input per output at each state;
    simulated from state 0 over 85 target outputs ->
    "0221300102031102321233020331300133010210312010033210023100121330211013010113020101111" (answer_sha256 MATCH).
  - Serpentine Film: 12x12 pixels, row field3^17 = mask, odd rows reversed; pixel^mask; flatten; indices ->
    "6FKX5ATYVLHUSGMEUZH5ZZOCJJ3NP5F5" (answer_sha256 MATCH).
- seq3: "Balanced Severance" + "Sealed Cargo" [SOLVED]
  - Balanced Severance: min cut cost 1542 with left (0,1,2,3,4,9,10,11,18,20,21);
    ans "1542|0,1,2,3,4,9,10,11,18,20,21".
  - Sealed Cargo: min 6 containers; lexicographic vector (0),(1,2,4),(3,11,12),(5,8,9,10),(6,14),(7,13);
    ans "6|0;1,2,4;3,11,12;5,8,9,10;6,14;7,13".
- seq4: "Stripe Morgue" + "Sable Grammar: Fractured Dialects" [IN PROGRESS]
  - Stripe Morgue [SOLVED]: 96 shards = 8 groups (10-byte tag; 12 shards each; coords 1..13 with 1 missing);
    GF(257) degree-7 poly per column (20 u16be values; 8 coeff rows of 20 bytes, constant first).
    Subset search over C(12,8)=495 finds unique poly per group agreeing with 10/12 shards.
    Bad shard IDs (16 total, 2/group) sorted:
    2QEKMZZCP,345TLU8SW,4TD39TCM2,AHC9Z7GR6,BJ5U5TZD9,DQAZVMUY2,EVYLQRBWC,G9NZJDT78,GJMYCKB57,H866XBCDL,K6FZDLGB7,N6JVW7N6A,NUBT7SALG,TLM5W63UG,VLD9EVXLF,XWRS5ZXPK
    Coeff bytes = frames: [idx:u8, len:u8(=140), text(len), crc32be(idx+len+text), zero pad to 160]; 8 chunks idx 0..7;
    all CRCs valid; chunk text concatenated (1120 ASCII chars) saved scratch/16/stripe_ans.txt (full answer:
    <1120 chars>|bad1,...,bad16).
  - Sable Grammar: Fractured Dialects [NOT SOLVED]: parallel-corpus.json with 830 examples
    (utterance of 3 surface words; gloss [subject, subject-number, verb, object, object-number, tense]) and
    32 query utterances. Needs segmentation/affix inference (word order varies with tense; plural irregular stems;
    query forms absent from training). Canonical answer: 6-field glosses hyphen-joined, joined by '|' in query order.

## Blockers / next steps
- seq4 record 1 (Sable Grammar) remains; then sequences 5..61 (57 more bespoke puzzles) remain.
- state.json holds answers up to seq3 only; Stripe Morgue answer is in stripe_ans.txt (record 0 only; seq4 answer
  requires BOTH records' canonical answers).

## Progress update (seq4 completed; seq5..seq17 solved; seq18 in progress)
All answers below are in scratch/16/state.json keyed by seq number; each next seq decrypted OK = verified.

- seq4: Stripe Morgue SOLVED (answer in state.json[4][0]) + Sable Grammar Fractured Dialects SOLVED (state.json[4][1]).
- seq5: "Latent Channel" (Viterbi cost 881 | 180-letter path) + "Fractional Press" (arithmetic coding; state[5][1]).
- seq6: "Glass Orchard: False Plates" + "Broken Telegraph: Lost Codebook" (state[6]).
- seq7: "Transposed Bitplanes" (bit perm out j <- in [6,3,5,1,7,4,0,2], XOR mask 0x60; RLE bitplanes;
  sha256 match; answer ZUV7B3DHZ3DSTFFOIPDFADDP7OD7ZSVMTTV77MEF7QPBVLAM) +
  "Weighted Syntax" (CYK weighted CFG, min cost 149, lex smallest tree; answer "149|A(A(C(1),...))" in state[7][1]).
- seq8: "Affine Transport" (calib consensus odd a=139, b=123; invert causal feedback with initial 106;
  sha256 match; answer LNDLPIV72C5QHRJPJO3EYB5YZBI54MNM5HUTRVY4YLFFDZKI) +
  "Mosaic of Salt: Damaged Tesserae" (7x7 jigsaw, rotation only, threshold 228, dark exterior edges <=6,
  anchor MYHCNELZ at (0,0) k=2, AC-3 collapses everything to singletons; answer in state[8][1]).
- seq9: "Violet Transit: Curfew Network" (DAG, time-dependent earliest departure >= arrival, energy<=48,
  risk<=32, deadline 102, all 4 colors, voucher on color 2 after N15 (stage>=1 at origin), minimize
  toll(174)->arrival(54)->lex nodes->voucher id; answer N00>N06>...>N48|E153|174|54) +
  "Matching Vault" (affine axis transform right = [+left3-223, -left1+79, +left4+174, -left0+137, -left2+77];
  match on 4/5 channels; state[9][1]).
- seq10: "Mutual Preference" (stable marriages brute force; only 2 stable; min cost 1488; lex min vector
  0,2,7,1,8,4,6,5,3; answer "1488|0,2,7,1,8,4,6,5,3") +
  "Fragmented Seating" (gap = minimum absolute difference i.e. |a-b| >= value; before = a earlier than b;
  unique arrangement state[10][1]).
- seq11: "Binary Lattice" (RANSAC GF(2) per output bit: 20 masks + const over 95 traces, <=9 faults;
  invert affine on 47 capture words; format %05x; state[11][0]) +
  "Coupled Placement" (QAP n=11; C branch&bound+DP; unique opt cost 6594; assignment 0,10,6,8,7,5,9,4,3,2,1;
  answer "0,10,6,8,7,5,9,4,3,2,1|6594").
- seq12: "Subset Transcript" (34 weights, choose 15; MITM on weight sum 8880667548 and sum cubes
  of one-based indices 154988; sha match; "0,1,2,7,10,13,15,18,19,23,24,26,27,28,32") +
  "Reordered Alphabet" (base32 permuted printable alphabet; '=' is a valid alphabet symbol (value 24) so
  first naive padding failed; map to standard alphabet then b32decode; sha match; 48 bytes at 256;
  "LLPNY53F2LKT6D5KIPI34UBFMZTJ62RLH2O4WEC5GLMMXNF4").
- seq13: "Numbered Shares" (p=65537, x recovered from (x^2+17x+9, x^3+3x); RANSAC degree-11 interpolation,
  31/40 agreement; sha match) + "Mixed Radix" (infer digit permutation from 28 probes; invert on target;
  integer 1987040792562; sha match).
- seq14: "Unglossed Register" (32-symbol prefix-free code 2..4 letters; pure propagation solved unique
  32-codeword dictionary; decode 404-char inscription -> 140 symbols, crc32 matches; answer state[14][0]) +
  "Erased Stripes" (6 shards stripe0 lanes 0..5; CRC ok; concat blocks, rstrip zeros -> 491B sha match;
  "BUBZYE5WQKD7NVHAKSZFREUTUPOEHJO36EMRWSXPS6GUFEAN").
- seq15: "Overlapping Export" (101-cell ring, 16-cell fragments rotated; fill all; answer state[15][0]) +
  "Residue Mirror" (roots of x^2-Sx+P; pick root satisfying both tags mod p; CRT 12 primes -> 104-bit int;
  sha match; "17636066485949431089821615341388").
- seq16: "Hidden Dendrite" (7 reps/pair, mode=5; 31 distinct heights; Kruskal-like dendrogram; 31 merges;
  state[16][0] 963 chars) + "Threefold Budget" (3D knapsack 24 items; DP + unique optimal subset;
  "1520|B03,B07,B08,B10,B14,B15,B18,B20,B22").
- seq17: "Rotated Bit Bus" (vote per output bit over 64 probes; perm p=[27,6,21,0,31,26,29,25,16,14,8,15,4,
  20,28,12,19,9,22,18,23,3,13,17,1,24,2,30,11,5,7,10], mask 0x48541e27; 9 probes 1-bit error; invert 8
  targets little-endian ASCII -> "KSR8XUR6G2PP4HFKP4UJJ7K5UHFDLTZ8" sha match) +
  "Twofold Inventory" (36 items, class counts [4,2,4,3,4]; MITM classes {0,1} x {2,3,4}; unique;
  "M00,M02,M09,M10,M13,M14,M16,M18,M20,M22,M24,M27,M28,M29,M31,M32,M35").
- seq18 (decrypted, IN PROGRESS): "Ivory Mosaic: Missing Runs" (24x24 nonogram, 7 rows + 7 cols with two None
  runs each; quadrants [78,73,81,77], diagonals [14,5]; line pattern domains moderate; propagation alone weak;
  ILP over line-pattern selection + cell consistency + quadrant/diagonal constraints running with HiGHS) +
  "Sheared Codebook" (Hamming(7,4) with even parity at 1,2,4; serializer perm [5,2,4,1,0,3,6], pol
  [0,1,1,1,0,0,0]; training 224 samples <=1 error; capture plane-by-plane with plane_tags mapping
  actual_plane<->tag; decode 248 words, Hamming correct, nibbles MSB-first -> 124 bytes; last 4 bytes big-endian
  CRC32 matches (0xee9df90a); msg 120 chars "2SK4NZ2WFHANPBWJ4F9JX9FC86LW22NVXNC94TKC29Z5L7527EBXTQTXRCVZBVD9SUELFAJPXBEUDVQVFN3C988X37BTBBDY3K5WYKDNTM3RJSQ55AF2QYUQ";
  answer = msg + "|5,2,4,1,0,3,6|0111000").

## Progress update (seq19..seq32 solved; all verified by next-seq decrypt)
- seq19: Circular Bloom (bidirected de Bruijn circular assembly, Eulerian circuit, 7 bridges) + Unwritten Parities.
- seq20: job-shop / nonogram? -> see state.json[20].
- seq21: Ghost Instrument (minority model of A is genuine) + Logbook.
- seq22: Signed Road Register (random spanning trees consensus) + ...
- seq23..seq30: see state.json; all verified.
- seq31: "Meridian Ash: Broken Datum" [SOLVED]
    transforms: A: (x,y)->(-2y,2x)+(310,-411); B: (x,y)->(3x,-3y)+(-172,733); C: (x,y)->(y,-x)+(540,216)
    (each unique, 10/14 ties; outliers 4 per frame: AT02,AT06,AT11,AT13,BT02,BT06,BT11,BT13,CT02,CT06,CT11,CT13)
    beacon (989,-117) with 19 genuine stations; false beacon (1200,-496) 18 stations.
    corrupted range IDs = complement of the 19 genuine: 47 IDs.
    answer state.json[31][0].
  "Textile Codec" [SOLVED]:
    codec = cyclic BWT (primary row lost) -> MTF over 95 printable ASCII (init table from witness majority)
    -> RLE of MTF *index* sequence as (count,index) pairs. IMPORTANT: decode = expand (count,index) to
    count copies of index, then stepwise MTF (move symbol to front per index step) - NOT move once per pair.
    authentic plaintext "dd|"+66 chars; CRC32 in header; prev low byte chain gives order; 17 groups = 16 chunks + decoy
    (decoy group crc=3238820566 prev=107 n=5, not needed).
    Repair: within each group replicas same length, few substituted bytes; majority per byte then enumerate
    observed values at differing positions; CRC definitively selects. Single-replica groups were intact
    under correct decode semantics.
    archive sha256 of concat 16 message chunks matches card 97cc74...
    answer state.json[31][1] (1056 chars). seq32 decrypt OK.
- seq32: "Single-Pass Itinerary" (Hamiltonian path 0->14 with precedence, Held-Karp);
    ans state[32][0] = "422|0,8,9,13,5,12,6,4,1,3,11,7,2,10,14".
    "Drifted Public Clocks" (per-channel integer quadratics a u^2+b u+c, a>0; RANSAC triples;
    9 channels x 13 tie pts; solve targets u<100000); answer_sha256 match;
    ans state[32][1] = "42056,28893,39676,73382,40164,25500,14391,48578,9326". seq33 decrypt OK.
- seq33 decrypted: "Residue Chronicle" + "Drift Register" (in progress).

## Progress update (seq33..seq60 solved; seq61 terminal = flag; VERIFIED)
All answers seq1..60 in scratch/16/state.json; every next seq decrypted OK = chain-verified.
Per-seq solver scripts: scratch/16/tools/solve33.py .. solve60.py (+ aux *.c / data files).
Record families solved in this range (two records per seq, reused across the archive):
- Causal Order, Textile Codec (corrected MTF-index RLE decode; seq44 needed same fix as seq31),
  Meridian Ash: Broken Datum (2D signed-perm x scale + beacon RANSAC), Anonymous Scans,
  Rotated Bit Bus, Single-Pass Itinerary (Hamiltonian path + precedence, Held-Karp),
  Red Dispatch: Shared Rig (2-task/crew scheduling MILP), Column Cipher (block subst + positional perm),
  Twofold Inventory (2D subset-sum MITM), Signed Road Register, Sable Grammar, Fragmented Seating,
  Phase Mesh (2-hop voting + ICM mod 257), Mosaic of Salt (7x7 jigsaw AC-3), Numbered Shares,
  Latent Channel (Viterbi), Calibration Film (BMP/PPM nibble prototypes + row shifts), Ivory Mosaic (nonogram CP),
  Binary Lattice (GF(2) affine RANSAC), Sequence Alignment (NW DP lexicographic tie-break),
  Interaction Ghost (ANF interaction RANSAC), Copper Ledger: Split Settlement (dedup, clock offsets, ledger
  reconciliation), Unglossed Register (prefix-free dictionary propagation), Weighted Syntax (weighted CFG CYK),
  Hidden Dendrite (ultrametric dendrogram from mode of 7 replicates), Differential Stream,
  Glass Orchard: False Plates (BMP fiducial lattice + bit extraction + CRC frames),
  Sheared Codebook (Hamming(7,4) + plane-to-bit mapping), Coupled Placement (QAP B&B),
  Composite Register (F257 affine RANSAC), Relative Datum (3D frame network + beacon),
  Threefold Budget, Trajectory Forge, Erased Stripes, Overlapping Export, Fragment Pool, Anonymous Erasure Rows.
Key notes for the harder ones in this range:
- seq37: Foundry/gate schedules answer must prefix "G00:7,1,6;...;G08:9,2,4|"; sort foundry cells by
  (second coord, first) with token "a.b" ("sorted_ab_ba" variant matched).
- seq42 "Projection Calc" MILP: sign bug in second big-M constraint (r2 = -mask coefficients not +); optimum 7.
- seq45/47 Sheared Codebook: plane-to-exported-bit mapping: sort plane_tags by actual_plane, exported j <->
  tag = sorted_pt[j].tag <-> block index = planes.index(tag) (actual [4,6,3,5,1,2,0] for seq47); validated on seq18.
- seq53 Viterbi reconstruction: track G = g[i][state] and need = G - ec[prev][obs[i-1]] (forgot emission subtraction).
- seq59 Network Projection: adjacency rows via numpy RANSAC over 25-subsets then round to ints (symmetric);
  Matching Vault transform: perm x signs enumeration with offset mode (11/13 calibration fit).
- seq18 Ivory Mosaic (nonogram) needed ILP over line-pattern selection (HiGHS) since propagation alone was weak.
- seq51/50/52/46 etc. solved with MITM/DP/CP as in the family list above.

## FINAL FLAG (VERIFIED)
- seq61 plaintext (terminal payload, not PLR4): BYPASS_CTF{palimpsest_index_3728eedc6adafdd0ff6359cb547e105e}
- submit_flag.py cid 16 -> {"success": true, "data": {"status": "correct", "message": "Correct"}}
- Challenge 16 "Palimpsest Index" COMPLETE.
