---
name: wlf-midnight-dispatch-sr-relay-chain
description: Two nested pcaps with app framing, XOR-mask chunk reassembly and a SHAKE256 answer-chained 18-sequence puzzle archive (BypassCTF WLF Midnight Dispatch)
---

# WLF Midnight Dispatch — Nested PCAPs + Answer-Chained Puzzle Archive (BypassCTF)

**Category:** Forensics / network. **Flag:** `BYPASS_CTF{4_fr3qu3ncy_c4rr13d_h0p3}` (challenge 34).

**Idea:** the capture is layered: outer fragmented UDP carrying 7 XOR-masked streams -> zlib -> inner UDP carrying records -> per-sequence SHAKE256-chain puzzle archive -> final literal flag.

**Stage 1 — outer pcap**
- IPv4 fragmentation: many UDP datagrams are fragmented out of order; reassemble by `(src,dst,proto,ip.id)` with 8-byte-unit offsets before parsing UDP payload.
- All 7 stations send to `198.51.100.10:43119` plus a control datagram from `192.0.2.1:41000` (`SRCTRL9\x00{JSON}`).
- Frame: `SR9` magic, stream u8, seq u16be, epoch u8, body_len u16be, body, CRC32be over everything before it.
- Filter: CRC valid **and** `epoch == control.epoch` (stale-epoch replicas fail CRC); dedup by seq. Order logical chunks by `(seq-first_seq) mod 65536` (seq wraps).
- Control JSON: `first_seq, epoch, length, calibration[9][a,b], sha256 per stream, compressed_bytes, archive_sha256`.
- Decode: per-stream mask = `bytes(hex(a) ^ hex(b))` (all 9 calibration pairs agree), chunk body XOR repeating mask starting at `mask_index = logical_index mod 8`. Verify each stream sha256, round-robin interleave bytes of streams 0..6, zlib inflate -> inner pcap (sha256 == `archive_sha256`).

**Stage 2 — inner pcap**
- 703 UDP datagrams -> 704-byte app frames + noise (`FILL`). Records: magic4 (`LDC3`/`LDP3`/`LDA3`), seq u16be, part u16be, total u16be, len u16be, payload, crc32be. Drop CRC-bad replicas.
- `LDP3`: sequence 0, 6 parts; duplicate parts resolved by zlib/len+anchor sha; reassembles to the initial "previous" string.
- `LDC3`: JSON control naming `count`, `domain`, chain rule.
- `LDA3`: archive index 1..18, parts concatenated in part order = one LNP3 container per sequence.
- Chain: `key = SHAKE256(domain_ascii || u32be(s) || previous_utf8)`; `plain = blob XOR key`; zlib inflate -> `LNP3` magic + repeated u32le length + JSON records. `previous` for seq s = canonical answers of the records of seq s-1 in printed order, joined by LF. Terminal record's plaintext is the flag.

**Stage 3 — 18 sequences x 2 records**
Each record is a small standalone puzzle whose canonical answer (verified against `answer_sha256` / CRC / archive sha) feeds the next key. Solvers live in `scratch/34/`: clock-fit with outlier devices, Berlekamp-Welch over F65537, Viterbi over rate-1/3 conv code, 8-state DP, circular convolution over F257, detuned stereo pilot recovery, RAID-XOR, canonical Huffman with missing code lengths, Hamming(7,4) with bit permutations, BWT+MTF+RLE, CRT subset search, RANSAC affine/FIR fits, postfix operator-bijection search, degree-7 twin-polynomial BW/factorisation, DFS topological ordering, quadratic clock fitting, and a recurrence over F251.

**Pitfalls**
- seq u16 wraparound (order by delta mod 65536, not raw value).
- epoch/CRC filtering before dedup; duplicate parts may be truncated/corrupt.
- "previous" is the immediately previous *sequence*'s answers in printed order, not the previous record's.

**Lesson:** verify every layer with its own hash before solving puzzles; the hash chain doubles as a per-puzzle oracle.
