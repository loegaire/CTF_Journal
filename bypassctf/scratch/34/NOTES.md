# Challenge 34 — WLF Midnight Dispatch (Forensics, 150)

## Status
- **VERIFIED FLAG**: `BYPASS_CTF{4_fr3qu3ncy_c4rr13d_h0p3}`
- CTFd submission via `scratch/submit_flag.py 34 '<flag>'` → `{"status":"correct","message":"Correct"}`
- Artifact: `artifacts/34/WLF_Midnight_Dispatch.pcap` (875,632 bytes, SHA256 02f1b7762f649413e78705d008303b8a4972cf0850ed0833cc4b176d6f21e45b)

## Stage 1 — Outer pcap ("Silent Relay")
- 4066 Ethernet/IPv4 packets, all one direction (src MAC CIMSYS_33:44:55 → dst 66:77:88:99:aa:bb).
- All IPv4 proto 17 (UDP), heavily IPv4-fragmented (frag offsets 0/24/48/72 etc), captured out of order.
- Flows (IPv4 src → 198.51.100.10:43119):
  - 192.0.2.20..26, sports 42000..42006 (stations 0..6)
  - 192.0.2.1:41000 — one control datagram `SRCTRL9\x00{JSON}`.
- Reassembly key: (src,dst,proto,ip.id), offsets in 8-byte units.
- App frame `SR9`: magic[3] `SR9`, stream u8, seq u16be, epoch u8, body_len u16be, body, CRC32be over all preceding bytes.
- Per stream: accept frames with CRC ok and epoch == control "epoch" (old-epoch replicas fail CRC), dedup by seq; 106 logical chunks (105×640 + last 624/623) in logical order `(seq-first_seq) mod 65536`.
- Control JSON fields: first_seq, epoch, length, calibration (9 pairs), sha256, assembly instructions, compressed_bytes 474764, archive_sha256 0c9d4f00...
- Calibration pair `[a,b]`: calibrated mask = hex(a) XOR hex(b) (all 9 pairs agree). Each chunk body XOR repeating 8-byte mask starting at mask index `logical_index mod 8` (logical_index = chunk index).
- Concatenate decoded chunks in order → verify per-stream sha256 (all 7 OK) → round-robin interleave bytes of streams 0..6 → 474764 bytes → zlib inflate → **inner pcap** (536,835 bytes, SHA256 0c9d4f007ed0ce9f779f400247f389ae48060793edd3b2652a76274846065d32 = archive_sha256).

## Stage 2 — Inner pcap
- 1405 packets, 192.0.2.11:53001 → 198.51.100.31:54001; 703 IPv4-reassembled UDP datagrams (704-byte payload frames + LDP3/LDC3 + FILL noise).
- App records (magic 4, sequence u16be, part u16be, total u16be, len u16be, payload, crc32be over preceding):
  - `LDC3` JSON control: count 18, domain "SR", stream `XOR SHAKE256(domain ASCII || sequence u32be || previous UTF-8); inflate zlib`, sequence 1-based, initial "recovered dispatch", previous = canonical record answers of the *immediately previous sequence* in printed order joined by LF, terminal = UTF-8 flag, anchor_sha256.
  - `LDP3`: sequence 0, 6 parts (0..5), duplicate parts resolved by zlib decompression + anchor sha256; reassembled compressed bytes sha256 == anchor_sha256 → decompresses to `DISPATCH-E5B241C50A25B46745FF3982A11009449B701063650A22E0` (= initial previous string).
  - `LDA3`: sequence = archive index 1..18, parts reassembled by part order after CRC filtering (old/bad replicas fail CRC); one LNP3 container per sequence.
- Chain: for seq s, blob = concat parts; key = SHAKE256(b"SR" + u32be(s) + prev); plain = blob XOR key; zlib inflate → `LNP3` magic + repeated u32le length + JSON record(s).
- Each decoded record is a puzzle; canonical answers feed the next sequence's key.

## Stage 3 — 18 sequences (2 records each) and solvers
State: `state.json` (seq_answers 1..17). Scripts in `scratch/34/`, records in `scratch/34/records/`.
1. **Drift Register** (clock fit raw=gain*t+bias+floor(t/period), 5 bad/device; answer IDs|params) + **Numbered Shares** (degree-11 poly over F65537 from 40 shares, 9 errors, Berlekamp-Welch; sha verify).
2. **Trellis Echo** (rate-1/3 conv code mem 4, infer masks 31/23/29 + pol 010, Viterbi, CRC32 ok) + **Differential Stream** (custom frames, delta/key decode, CRC chain, archive sha; offset 256 48 bytes).
3. **Latent Channel** (8-state DP min cost 958, lexicographic path) + **Redundant Delta Log** (5 replicas, majority + CRC, sha verify).
4. **Circular Multiplication** (circular conv over F257, kernel recovered, invert 2 target vectors) + **Phantom Choir: Detuned Pilot** (stereo L-R, pilot gives stretch 41/40, alternating 820/656 samples from 394, tones scaled 40/41, sync R8XE7K, 48 symbols + 7 base32 CRC digits `AFHJZ8J` = crc32(msg)).
5. **Last Logbook: Anonymous Media** (amber+obsidian 18-char halves, clock offsets +473/-219, header digest sha256 check, chain 42 from genesis to terminal) + **Anonymous Erasure Rows** (F257 degree-5 polys, lane_calibration pairs [lane,x], 2 erasures/stripe; sha verify).
6. **Spectrum Card** (32 tone pairs over 26 candidates, clock factor 39/40, training codebook, main: 77 symbols, start 254, alternating 624/702, sync RVANSS, 64 msg + 7 CRC digits; answer msg|codebook) + **Lane Permutation** (8 lanes, masks/perm from 38 calibration vectors (4 bad), reconstruct, archive sha; offset 256).
7. **Erased Stripes** (RAID-XOR shards, reconstruct lanes, archive sha; offset 256) + **Archive of Echoes: Broken Directory** (rev A LE / rev B BE frames, whitening, RLE, XOR-delta, CRC, parent-tag chain 29 blocks → archive sha; full 993-B plaintext answer).
8. **Eight-Lane Stegogram** (bit perm+mask from 80 probes (11 bad), Hamming(7,4) decode, sha verify) + **Sequence Alignment** (DP edit alignment, cost 161, lexicographic min op string D<I<M).
9. **Textile Codec** (BWT+MTF(initial table from witness majority)+RLE, 16-block chain by CRC low byte to terminal CRC, archive sha; 1056-char concat) + **Residue Chronicle** (24 prime channels, affine params from 13 vectors (2 bad), CRT subset search among C(24,5), N 148-bit + 5 corrupt channels; sha verify).
10. **Resonance Kernel** (9-tap FIR + bias, RANSAC on 41 trials (9 bad), circularly rotated ring inversion → crc32; answer msg|coeffs+bias) + **Broken Telegraph: Lost Codebook** (canonical Huffman, 4 missing lengths [4,5,6,7] permutations, 2 bit-burst repairs in transmitted lane stream, correct deinterleave = contiguous lane chunks then interleave, CRC32 verify; answer msg|bursts|lengths).
11. **Postfix Scriptorium** (6! operator bijection vs 35 calibrations (5 bad), evaluate 60 postfix exprs → crc32 ok; answer msg|tag:op pairs) + **Adjacent Powers** (probes col1→col2 give permutation p; preimages of targets; sha verify).
12. **Sheared Codebook** (Hamming(7,4) perm 5,2,3,1,4,6,0 + pol 0011110 from 224 noisy samples; plane-by-plane capture via plane_tags; 248 words; CRC32 ok) + **Fragment Pool** (page fragments CRC; frames seq/parent/payload/digest/crc; chain 6 frames to terminal digest; payload sha verify).
13. **Transposed Bitplanes** (8 RLE bitplanes; bit perm+pol from 64 samples; archive sha; offset 256) + **Parity Cathedral: Twin Choirs** (two degree-7 polys, unordered pairs, BW recover S=f+g and P=fg over F65537, factor roots/KK, order vectors lexicographically, 9 bad x's).
14. **Carved Record Trail** (scan image for marker 9d5352, records CRC+sha256[:16] digest, parent-digest chain to terminal; payload sha verify) + **Affine Transport** (output=(205*input+248)%256 from 41 calibrations (6 bad), causal feedback invert with IV 227; archive sha; offset 256).
15. **Binary Lattice** (20-bit GF(2) affine, RANSAC per output bit from 95 traces, invert 47 captures to 5-hex-digit inputs) + **Stripe Morgue** (F257 degree-7 polys, 8 groups×12 shards, BW e=2 per column; 2 corrupt shards/group; frames index/len/text/CRC32/zero pad ordered 0..7; 16 bad shard IDs).
16. **Overlapping Export** (15 rotating 16-cell fragments of 101-cell source, left-rotation convention; answer hash) + **Drifted Public Clocks** (9 integer quadratics a>0 fitted robustly from 13 tie points each, solve targets for ref ticks <100000; sha verify).
17. **Causal Order** (24 events, precedence DAG + 6 group slot_sum/weighted constraints, backtracking, order CRC32 1620542251 match) + **Feedback Alphabet** (mod 251 recurrence c[i]=m[i]+k[i%6]+222*c[i-1], IV 81; 1 bad calibration cell; decrypt 32-char msg; sha verify).
18. **Terminal**: LDA3 seq 18 has 1 part (44 B), XOR zlib → 36-byte UTF-8 terminal:
    `BYPASS_CTF{4_fr3qu3ncy_c4rr13d_h0p3}`

## Verification
- Outer stream sha256s all matched.
- archive sha256 (outer): 0c9d4f00... matched.
- Inner LDP3 compressed anchor sha256: 020aa81d... matched.
- Every puzzle with answer_sha256/CRC/archive hash matched.
- Final flag accepted by CTFd (`Correct`).

## Files
- `scratch/34/chainlib.py`, `chain_state.py` — inner decode/chaining framework, `state.json`
- `scratch/34/solve.py` — outer pcap reassembly + decode + inflate to archive.bin
- `scratch/34/records/` — decoded JSON records per sequence
- per-puzzle solver scripts `p1_solve.py`, `p2_solve.py`, `inner_*.py`, `seq*_answers.json`
- `scratch/34/archive.bin` — 536835-byte inner pcap; `interleaved.bin`
