# Challenge 31 — FEDRA Blackout Logs (state/notes)

Artifact: /home/thinh/ctf/bypassctf/artifacts/31/FEDRA_Blackout_Logs.img (read-only)
Scratch: /home/thinh/ctf/bypassctf/scratch/31/

## Outer layer BLKCAP7 (SOLVED)
- Header "BLKCAP7\0" + u32le json_len + u32le rec_count(1383) + JSON; then 1383 records of 1040 bytes:
  BSEC magic(4), physical tag u16le, generation u16le, kind u8, reserved u8, body_size u16le, 1024-byte body,
  CRC32le. All CRC valid. Tag mapping = 16-bit bit permutation then fixed XOR mask (mask=8420); inverse verified for all 65536.
- Root entry kind5 -> 5 kind4 refs -> 82 kind3 records -> 205 extent descriptors.
  Extent = {extent, lanes[5 logical addrs], parity logical addr, generation, digest}.
  Each extent has one missing committed data lane (kind1) recovered by XOR with parity (kind2); digest = SHA256(concat 5 lanes).
  Concatenated lanes = 1,049,600 bytes, truncated to compressed_length 1,045,182, zlib inflate -> 1,062,912-byte BLKT2 image.
  sha256 == archive_sha256 e112673d77a2b61c21d073b6b7a22013b4f11441e722356f6b087df7a8518fc9 (VERIFIED).
- Extracted inner image saved to scratch/31/data/archive.bin.

## Inner image BLKT2 (old layer SOLVED)
- BLKT2\0 + 32-byte root digest + "\n" + spec; 2076 sectors.
- Old PALM2-family layer: sectors 0..1338; CLK2/HIX2/PLF2 records.
  - digest = SHA256(seq|tick|id|prev|payload); payload = (A||B) XOR prev, A/B are 16-byte fragment fields from medium 0/1.
  - Accepted HIX2 per seq via chain prev[seq+1]=sha(accepted seq); seq0 prev=0; seq23 sha = header root digest.
  - Accepted payloads start 'D' (0x44) or 'N' (0x4e). D records: 'D', index:u8, size:u8, data.
  - D chunks (seq 3,9,17 idx 0,1,2; sizes 25,25,12) concatenated in index order -> zlib ->
    b'DISPATCH-6B135D94C2FF86ABE173F6AAD456048318C448D4A7F0D180' (57 bytes).
- PLV4 record at sector 1339: JSON edition 4, count 61?? NO for C31: count 17, transport PLX4,
  stream XOR SHAKE256(domain ASCII || seq u32be || previous UTF-8); inflate zlib; domain "BA";
  initial previous = recovered dispatch string (b'DISPATCH-...'); previous for seq k+1 = canonical answers of seq k's records in printed order joined by LF.
- PLX4 sector: "PLX4"+u16be seq+u16be part+u16be parts+u16be size+bytes+crc32be(prefix+bytes)+zero pad.
  Duplicates exist; use CRC-valid copy. All 17 sequences complete.

## PLX4 chain (domain BA, 17 sequences), state: scratch/31/state.json
Solved answers:
- seq1:
  ans0 "Carved Record Trail" = "28VTHJ3PHM2CYEH3DHW59T3WU5BZG8C2JGV6U44QR6GYZDZG" (answer_sha256 verified)
  ans1 "Last Logbook: Anonymous Media" = 610-char string (42 ids + "|" + sha256) stored in state.json
- seq2:
  ans0 "Red Dispatch: Shared Rig" = "C00:J06>J03|C01:J12>J09|C02:J06>J11..." (see state.json; "28|..." no that's seq4)
  ans1 "Archive of Echoes: Broken Directory" = 957-byte string (archive_sha256 verified)
- seq3:
  ans0 "Matching Vault" = 367-char "leftID:rightID,..." (23 pairs)
  ans1 "Scarred Inscription" = 276-char concat of 12 originals (each CRC32 verified)
- seq4:
  ans0 "Factory Interlock" = "28|0,0,2,3,0,1,3,2,2,4,3,4,1,1,4"
  ans1 "Drifted Public Clocks" = "26642,39109,78696,3650,67941,33048,57978,17328,6614" (answer_sha256 verified)
- seq5:
  ans0 "Reordered Alphabet" = "XRM347SB3D3X5B4H4KFK373I3YVVJTN2DIWU5IYPQQRRCVU4" (archive_sha256 verified)
  ans1 "Calibration Film" = "UR4TM5BGYBSVNMLW3345X6YWJUVPCJDESY4HNWQO4U67XFHS" (archive_sha256 verified)
- seq6 (IN PROGRESS):
  ans0 "Causal Order" = 24 IDs chronology, order_crc32 verified (see state.json '6'? not yet saved).
  ans1 "Textile Codec": 16 parts; 56 weave files = 16 similarity clusters (replica families).

## Textile Codec findings
- codec-calibration.json: possible_characters 32..126; witnesses 95 entries {index, observations[4]}.
  Majority per index (all >=3 agree) gives initial MTF table init (permutation of printable ASCII).
- weave file: crc32be:u32 | size:u16 | parent:u8 | run stream (count,index pairs; count 0 invalid).
  MTF decode with init -> L; L is cyclic-BWT last column of plaintext P; try all primary rows p, check rotation
  starting "dd|" with chars allowed; the plaintext CRC32 must match block CRC.
- Authentic plaintext = 2 decimal digits + '|' + 66 chars from alphabet "23456789ABCDEFGHJKLMNPQRSTUVWXYZ" (32 chars).
  Chunk index = two digits; chain order (by parent tag = low byte of previous genuine block CRC) equals chunk index order:
  00..15.
- Known genuine (decoded cleanly, crc matches):
  pos2: 000 "02|LU3ESEQQKJRMRSKUBTTA5HHRBZXLH95JPPTQE9G88K2QPYY9JMM7VZNQFQEQ3KMWRZ" crc 3460989762
  pos3?: no
  pos4: 012/040 "04|R7EZAE4S55LWMKE9Y65TWVG4RB7GJK9LDPENEB6KSQN2C64S4HV37AWA9RYR7E4W4K" crc 1275811684 (040 header crc corrupt)
  pos5: 001 "05|CRNDCW8RQBDBFH3RWD4Y2UNAVE3LPHF22K9SAC4UPEE8WQEQVYTBBBUYVXHWS8TVY4" crc 3549404247
- Chain (via header crc low bytes and parent tags) order:
  pos0 c12(029) -> pos1 c15(041/044) -> pos2 c0(000 "02") -> pos3 c9(018) -> pos4 c3(012 "04") -> pos5 c1(001 "05")
  -> pos6 c6(011/031/032/033) -> pos7 c7(015/020/055) -> pos8 c4(008/023/025/039/047/052) -> pos9 c14(037)
  -> pos10 c11(028) -> pos11 c2(002,042,...) -> pos12 c10(019) -> pos13 c8(016) -> pos14 c5(009/027/051)
  -> pos15 c13(030, header crc = terminal_crc32 2136192382)
- Damage model: replicas = byte substitutions vs genuine in raw file (header and/or run stream),
  sometimes shared along a corruption tree. Consensus != genuine in most clusters.
- Cross-check: chunk prefix "dd" determines exact expected count of '0'/'1' in L (since message alphabet has no 0/1):
  e.g. "15" -> exactly one '1'; "07" -> one '0'.
- Repairs found so far (candidate; multiple false-positive plaintexts exist when only low byte is enforced!):
  - 029: 2-index edits (pairs 9:90->92, 56:24->17) -> "00|QFD6V6JFPQJBYKG94ZJUVZMT4ZRZH2PYJ8LNKPVFXG5FM2C2K4XVNNM3BDECYMCKGN" low 131 (matches pos1 parent 131)
    NOTE: another 2-edit repair exists (pairs 64,66) with same low 131 -> NOT unique by low byte.
  - 019: 2-index edits (9:35->46, 66:2->17) -> "12|D6X3NQ7MGLARR2CSK9RCHK25PFKMSZCC237997VARL7LJMBQPL7LBLGL66BMWGTG7D" low 88
  - 041: 2-index edits (21:14->7, 36:4->21) -> "01|54WWLQ78UTNT9QBW4Z7SPDGQC9AE74N33MHVSF6TA8N9UQQB4MNEYNDWJKQNFWG5LE" low 167
  - 031: 2-index edits (43:25->18, 65:20->14) -> "06|LDH7ZD8H24MNQBUN538SEHX8UU43EJ6C98U60G678VUSPB24YKJECE37H6CA4F8F72" low 247
  These may be false positives; exact full CRC match still required to be confident.
- Tools written: tools/lib.py (PLX4 load/decrypt/parse), tools/textile.py (clusters/decoder),
  tools/lrepair.c (L-space 1-2 char subs), tools/permrepair.c, tools/suffixrepair(2).c,
  tools/runrepair2.c (2 index subs, low/exact/prefix), tools/dfsrepair.c (bounded-edit index DFS).
- DFS budget-3 exact-target search running in background (029,019,041,044,031,011,030).

## Textile Codec — RESOLVED (corrected MTF semantics) and seq6..17
- SUPERSEDED: the blocked conclusion above came from a wrong MTF decode. The Textile run stream (count,index)
  is RLE over the MTF INDEX sequence: expand each pair to `count` copies of `index`, then run stepwise MTF:
  sym = table.pop(index); out.append(sym); table.insert(0,sym). Do NOT move once per pair.
- With corrected decode: all 16 chunks decode directly from an unmodified replica, LF single-cycle verified,
  archive sha256 8e8da989e733d018d306e54c72df8cfce0e8099febc2882a427531cbfc08c2b5 matched.
  seq6 ans1 = 1056-char concat of chunks 00..15 (state.json[6][1]); seq6 ans0 = Causal Order 24 IDs
  (order_crc32 matched). Earlier repair searches obsolete.
- seq7: "Transposed Bitplanes" (7 samples, 1 error; perm over 7 bitplanes maximizes agreement to 205/210,
  XOR mask 0xc3; invert to 48 chars) + "Masked Parity Volume" (6 data + 1 parity byte rows; parity = XOR of
  six data bytes; perm [2,5,3,0,4,1,6,7]; recover erased data via parity; sha matched).
- seq8: "Trajectory Forge" (quadratic x(t),y(t); params 1345,-480,9,-18,2,-2 over 11 ticks) +
  "Erased Stripes" (lanes 0..6, lane 5 lost; lane5 = lane6 XOR lanes0..4; concat 6x192 trim to 491; sha matched).
- seq9: "Twofold Inventory" (2D subset-sum MITM) + "Signed Road Register" (signed offsets, 6 false constraints,
  random spanning trees; 23 tokens).
- seq10: "Sable Grammar: Fractured Dialects" (morphology: qu-/za- prefixes, il/or number, um/ak/es tense,
  word order by tense -> 32 glosses joined |) + "Overlapping Export" (rotated ring fragments; convention B:
  original[i]=vals[(i-rot)%16]; 22-number answer).
- seq11: "Fragment Pool" (6 frames x 5 fragments; pick CRC-valid page per (frame,idx); blake2s-96 digest chain
  from zero; terminal digest matched) + "Fragmented Seating" (arrangement CSP, 10 seats).
- seq12: "Anonymous Erasure Rows": per stripe 7 of 9 lanes remain; lane->x from lane_calibration; fit degree-5
  polynomial over F257 (6 coefficients = 6 ASCII bytes constant-first), verify 7th point; concat 8 stripes
  sha256 matched -> "HQY9P8U224A66PPHVSWE4354L6QVZ2RT5YSY432HGG65RS76".
  "Mosaic of Salt: Damaged Tesserae": 7x7 PPM jigsaw, AC-3 with edge distance <=228, dark exterior edges <=6,
  anchor V6TSFVUF upper-left; state k = clockwise quarter turns, OE[t][k][s]=E0[(s-k)%4]; 49 `tile:k` row-major.
- seq13: "Drift Register": raw = gain*t + bias + floor(t/period); gain in {2,3,4,5}, period 6..10,
  bias -800..800; 35 calibration readings/device, 5 wrong; modal (g,p,b) gives 30/35 for each device;
  invert raw by binary search (monotone); sort 100 events by recovered t (all distinct); answer
  ids|D00:4,-155,10;D01:5,698,8;D02:2,171,8;D03:3,613,8;D04:3,370,9;D05:5,-60,7;D06:4,-84,8.
  "Redundant Delta Log": 5 replicas/row, <=2 altered stored bytes each; plaintext chain
  p_i = stored_i XOR key XOR p_{i-1}, p_{-1}=starting prev. Majority vote fails at one position, so solved
  CRC32 target with GF(2) linear syndrome search over 64 plaintext bits (error weight <=2): unique printable
  8-byte plaintext per sequence; concat 6 sequences sha256 matched.
- seq14: "Circular Bloom: Repeated Islands": 6 reads per length-17 window + 1 error read; canonical 17-mers,
  multiplicity round(count/6); orientation split x_c (copies of canon(c), m-x_c of rc(c)) must satisfy de Bruijn
  balance A x = b (integer). Nullity 7. Enumerated 2^7 bridge orientation hypotheses (h1: (left,right),
  h2: (rc(right),rc(left)); start_distance 55) plus anchor em[anchor]>=1 as bounds on x, solving each with
  scipy.optimize.milp -> exactly 1 feasible combo (0,1,1,1,0,1,1) and one x (repeats all-or-nothing).
  DFS over de Bruijn multigraph with bridge expected-position constraints found unique 742-char circle from
  anchor; verified k-mer multiset and all 7 bridges.
  "Threefold Budget": 3D knapsack DP (24 items, budgets 94,89,105), tie lexicographically smallest ID list:
  1349|B01,B02,B03,B06,B07,B10,B14,B15,B22.
- seq15: "Unglossed Register": 32-symbol prefix-free lexicon (lexemes 2..4 chars), 224 3-symbol examples;
  DFS + propagation over split choices yields unique dictionary; decode long inscription: 140 symbols,
  crc32 1361438247 matched; answer msg|lexemes in supplied symbol order.
  "Stripe Morgue": 8 groups (10-byte ASCII tag) x 12 shards, F257 degree-7 polynomial, 20 columns;
  shard = tag(10) + x(1) + 20 x u16be. Corrupt pair per group found by requiring remaining 10 shards fit a
  degree<=7 poly in ALL 20 columns (C(12,2)=66 candidates -> unique pair; 16 bad IDs total).
  8 coefficients x 20 columns = 8 rows of 20 bytes, constant first; per group frame = idx:u8, len:u8(=140),
  text, crc32be(idx|len|text), zero pad. Chunks idx 0..7 concat (1120 chars) | bad IDs sorted ascending.
- seq16: "Affine Transport": output=(a*input+b) mod 256; 41 calibration pairs, 6 faults; best a=231,b=144
  (35/41). Encoded E_i = (a * (P_i XOR E_{i-1}) + b) mod 256, E_{-1}=220; invert P_i = inv_a*(E_i-b) XOR E_{i-1};
  sha256 matched; answer = P[256:304] = XAYQFMDN5V677LJHENZ3JUNXVXZ6NRW5ETE4II7MPW4BX2OL.
  "Differential Stream": header seq:u16, parent_crc:u32, len:u16, crc:u32 (BE);
  stored_i = P_i XOR P_{i-1} XOR ((parent_crc XOR seq*41)&255), P_{-1}=0; keep CRC-valid replicas only;
  chain seq0 (437 B) + seq1 (54 B) = 491 B; sha256 and terminal_crc matched;
  answer = stream[256:304] = VT24CKBJ2LNPJBWCO7JPXGWTBYCG4XTKSSUTZ3KA42BAKB3I.
- seq17: terminal payload (31 bytes, not PLR4): flag.
  FLAG VERIFIED via submit_flag.py cid 31 -> {"status":"correct"}:
  BYPASS_CTF{7h3_c17y_n3v3r_w0k3}

All seq1..16 canonical answers are in scratch/31/state.json; seq17 plaintext is the flag.
